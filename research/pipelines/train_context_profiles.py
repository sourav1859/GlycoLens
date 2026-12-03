"""Train-only C0–C3 candidates, not admitted application artifacts.

The caller must first freeze the audited metadata manifest. No calibration/test
targets are accepted here. All levels use the same eligible meals and native
24-hour history. Calibration, independent evaluation and verified packaging are
separate gates; fitting a candidate never enables the application option.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json

import numpy as np
from sklearn.model_selection import GroupKFold

from research.evaluation.context_comparisons import ComparisonProtocol
from research.models.adapters.base import ForecastExample
from research.models.adapters.context_profiles import COUNTS, VERSION, profile_features
from research.models.adapters.metabonet_tabular import MetaboNetTabularAdapter


@dataclass(frozen=True)
class TrainingSample:
    identity_group: str
    event_id: str
    role: str
    example: ForecastExample


@dataclass
class ProfileCandidate:
    context: str
    feature_names: tuple[str, ...]
    point_model: MetaboNetTabularAdapter
    manifest_sha256: str
    chosen_leaves: int
    cv_macro_mae: dict[int, float]
    feature_version: str = VERSION
    admission_status: str = "UNVALIDATED_POINT_CANDIDATE"

    def predict_points(self, request):
        values, names = profile_features(request, self.context)
        if names != self.feature_names:
            raise ValueError("profile feature order changed")
        return self.point_model.predict_array(
            values[None, :], np.array([request.target_history[-1].value])
        )[0]


def _weights(groups):
    counts = Counter(groups)
    return np.array([1 / counts[g] for g in groups])


def fit_profiles(samples, manifest):
    protocol = ComparisonProtocol()
    value = {k: v for k, v in manifest.items() if k != "sha256"}
    expected = hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()
    if (
        manifest.get("schema_version") != "comparison-subject-manifest-1"
        or manifest.get("sha256") != expected
    ):
        raise ValueError("unchanged frozen subject manifest required")
    if (
        manifest.get("protocol") != json.loads(json.dumps(protocol.__dict__))
        and manifest.get("protocol") != protocol.__dict__
    ):
        raise ValueError("training protocol differs from the frozen manifest")
    admitted = {r["identity_group"] for r in manifest["subjects"] if r["role"] == "train"}
    seen = set()
    ordered = sorted(samples, key=lambda s: (s.identity_group, s.event_id))
    if not ordered:
        raise ValueError("nonempty training cohort required")
    for sample in ordered:
        if sample.role != "train" or sample.identity_group not in admitted:
            raise ValueError("holdout target cannot enter training or search")
        if (sample.identity_group, sample.event_id) in seen:
            raise ValueError("duplicate training event")
        seen.add((sample.identity_group, sample.event_id))
        values, names = profile_features(sample.example.request, "C3")
        if any(
            values[names.index(name)] != 1
            for name in (
                "meal_carbs_present",
                "meal_protein_present",
                "meal_fat_present",
                "meal_fiber_present",
            )
        ):
            raise ValueError("paired C0–C3 training requires complete reviewed current nutrients")
    groups = np.array([s.identity_group for s in ordered])
    current = np.array([s.example.request.target_history[-1].value for s in ordered])
    targets = np.array([[p.value for p in s.example.target.points] for s in ordered])
    if len(set(groups)) < protocol.folds:
        raise ValueError("three disjoint training-subject folds required")
    folds = tuple(GroupKFold(n_splits=protocol.folds).split(np.zeros(len(ordered)), groups=groups))
    output = {}
    for level in protocol.contexts:
        pairs = [profile_features(s.example.request, level) for s in ordered]
        x = np.stack([p[0] for p in pairs])
        names = pairs[0][1]
        if x.shape[1] != COUNTS[level] or any(p[1] != names for p in pairs):
            raise ValueError("inconsistent feature schema")
        scores = {}
        for leaves in protocol.leaves:
            errors = defaultdict(list)
            for train, valid in folds:
                if set(groups[train]) & set(groups[valid]):
                    raise ValueError("subject leakage in training folds")
                model = MetaboNetTabularAdapter(
                    algorithm="lightgbm", parameter=leaves, history_hours=24, profile="events"
                )
                model.fit_arrays(
                    x[train], targets[train], current[train], sample_weight=_weights(groups[train])
                )
                predictions = model.predict_array(x[valid], current[valid])
                for i, error in zip(valid, np.mean(np.abs(predictions - targets[valid]), axis=1)):
                    errors[groups[i]].append(float(error))
            scores[leaves] = float(np.mean([np.mean(v) for v in errors.values()]))
        chosen = min(scores, key=lambda leaf: (scores[leaf], leaf))
        model = MetaboNetTabularAdapter(
            algorithm="lightgbm", parameter=chosen, history_hours=24, profile="events"
        )
        model.fit_arrays(x, targets, current, sample_weight=_weights(groups))
        output[level] = ProfileCandidate(level, names, model, manifest["sha256"], chosen, scores)
    return output

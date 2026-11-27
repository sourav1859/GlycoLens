from pathlib import Path

import pytest

from backend.app.services.catalog.contracts import CatalogError
from scripts.catalog.select_release import plausible_density, select
from backend.app.services.catalog.contracts import serving_label_conflict


@pytest.mark.parametrize('label,grams,conflict',[
    ('269g','283',True),('28 g','28',False),('100 grams','100.5',False),
    ('100g','102',True),(None,'28',False),('1 cup (28g)','28',False),
    ('1 oz','28',False),('0g','28',True),('0.5 g','1',True),
])
def test_explicit_gram_label_must_agree_with_numeric_serving(label,grams,conflict):
    assert serving_label_conflict(label,grams) is conflict


@pytest.mark.parametrize(
    "values,expected",
    [
        (
            {
                "calories": "500",
                "total_carbs_g": "60",
                "protein_g": "10",
                "total_fat_g": "20",
                "dietary_fiber_g": "5",
            },
            True,
        ),
        (
            {
                "calories": "5000",
                "total_carbs_g": "60",
                "protein_g": "10",
                "total_fat_g": "20",
                "dietary_fiber_g": "5",
            },
            False,
        ),
        (
            {
                "calories": "500",
                "total_carbs_g": "80",
                "protein_g": "30",
                "total_fat_g": "20",
                "dietary_fiber_g": "5",
            },
            False,
        ),
        (
            {
                "calories": "NaN",
                "total_carbs_g": "60",
                "protein_g": "10",
                "total_fat_g": "20",
                "dietary_fiber_g": "5",
            },
            False,
        ),
    ],
)
def test_physical_density_bound(values, expected):
    assert plausible_density(values) is expected


def test_source_selection_cannot_invent_owner_confirmation():
    with pytest.raises(CatalogError, match="confirmation"):
        select(Path("nonexistent-private-package"))

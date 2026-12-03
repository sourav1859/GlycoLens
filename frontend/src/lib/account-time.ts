/** Display in the saved account zone; transport and stored instants remain UTC. */
function localParts(at: Date, zone: string) {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: zone, year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
  }).formatToParts(at);
  const part = (name: string) => Number(parts.find(p => p.type === name)!.value);
  return [part("year"), part("month"), part("day"), part("hour"), part("minute"), part("second")];
}

export function formatAccountTime(value: string, zone: string) {
  try {
    const at = new Date(value);
    if (!Number.isFinite(at.getTime())) return "Time unavailable";
    return `${at.toLocaleString(undefined, {timeZone: zone, timeZoneName: "short"})} (${zone})`;
  } catch {
    return "Time unavailable";
  }
}

export function accountTimeInput(value: string, zone: string) {
  if (!value || !Number.isFinite(Date.parse(value))) return "";
  const [year, month, day, hour, minute, second] = localParts(new Date(value), zone);
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${year}-${pad(month)}-${pad(day)}T${pad(hour)}:${pad(minute)}${second ? ":" + pad(second) : ""}`;
}

export function accountInputToUtc(value: string, zone: string) {
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2}))?$/.exec(value);
  if (!match) throw new Error("Choose a complete local date and time.");
  const wanted = match.slice(1).map(v => Number(v ?? 0));
  const [year, month, day, hour, minute, second] = wanted;
  if (year < 1970 || year > 2100 || month < 1 || month > 12 || hour > 23 || minute > 59 || second > 59)
    throw new Error("Choose a valid local date and time.");
  const nominal = Date.UTC(year, month - 1, day, hour, minute, second);
  const calendar = new Date(nominal);
  if (calendar.getUTCFullYear() !== year || calendar.getUTCMonth() !== month - 1 || calendar.getUTCDate() !== day)
    throw new Error("Choose a valid local date and time.");
  // Observe offsets on both sides of a possible transition. Never guess which
  // occurrence of a repeated DST hour the user intended or shift a missing hour.
  const offsets = new Set<number>();
  for (let hours = -48; hours <= 48; hours += 6) {
    const sample = nominal + hours * 3600000;
    const [y, m, d, h, min, sec] = localParts(new Date(sample), zone);
    offsets.add(Date.UTC(y, m - 1, d, h, min, sec) - sample);
  }
  const candidates = [...offsets].map(offset => nominal - offset).filter(at =>
    localParts(new Date(at), zone).every((part, i) => part === wanted[i]));
  if (!candidates.length) throw new Error("This local time does not exist in your account timezone. Choose a time outside the clock change.");
  if (candidates.length > 1) throw new Error("This local time occurs twice in your account timezone. Choose an unambiguous time outside the clock change.");
  return new Date(candidates[0]).toISOString();
}

export function formatSourceAge(seconds: number) {
  const minutes = Math.max(0, Math.floor(seconds / 60));
  return minutes < 60 ? `${minutes}m` : `${Math.floor(minutes / 60)}h ${minutes % 60}m`;
}

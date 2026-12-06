import { AsyncState } from "../../components/ui/AsyncState";
export function ForecastLoading(){return <div className="forecast-skeleton" aria-busy="true"><AsyncState title="Opening forecast workspace…" message="Loading saved research information."/><div className="skeleton-line"/><div className="skeleton-line"/><div className="skeleton-line"/></div>;}

export const primaryNavigation = [
  { href: "/home", label: "Home", icon: "home" },
  { href: "/search", label: "Search", icon: "search" },
  { href: "/meals", label: "Meal log", icon: "meal" },
  { href: "/forecasts", label: "Forecasts", icon: "chart" },
  { href: "/nutrition", label: "Nutrition", icon: "nutrition" },
] as const;

export const accountNavigation = [
  { href: "/favorites", label: "Favorites", icon: "heart" },
  { href: "/profile", label: "Profile", icon: "profile" },
  { href: "/settings", label: "Settings", icon: "settings" },
  { href: "/notifications", label: "Notifications", icon: "bell" },
  { href: "/help", label: "Help & information", icon: "help" },
] as const;

export function primaryRouteFor(path: string) {
  if(path.startsWith("/research/dexcom/"))return "/forecasts";
  if(path==="/demo")return "/demo";
  if(path.startsWith("/demo/")) {
    if(/^\/demo\/(context-comparisons|forecast-requests|forecasts)(\/|$)/.test(path))return "/demo/forecasts";
    if(/^\/demo\/(recipes|products|ingredients)(\/|$)/.test(path))return "/demo/search";
    return simulationNavigation.find(item=>item.href!=="/demo"&&(path===item.href||path.startsWith(item.href+"/")))?.href;
  }
  if (path === "/scan" || path === "/recipes/analyze") return "/meals";
  if (path.startsWith("/recipes/") || path.startsWith("/products/")) return "/search";
  return primaryNavigation.find(item => path === item.href || path.startsWith(item.href + "/"))?.href;
}

export function routeTitle(path: string) {
  if(path.startsWith("/research/dexcom/forecast-requests"))return "Dexcom sandbox trends";
  if(path.startsWith("/demo/context-comparisons"))return "Input comparisons";
  if(path.startsWith("/demo/forecast-requests"))return "Saved forecast requests";
  if(path.startsWith("/demo/research-results"))return "Research evaluations";
  if(path.startsWith("/demo/favorites"))return "Simulation favorites";
  if(path.startsWith("/demo/legacy"))return "Legacy history";
  return [...primaryNavigation, ...accountNavigation,...simulationNavigation].find(item => path === item.href)?.label ?? [...primaryNavigation,...simulationNavigation].find(item=>item.href===primaryRouteFor(path))?.label ?? "GlycoLens";
}

export const simulationNavigation = [
  {href:"/demo",label:"Simulation",icon:"home"},
  {href:"/demo/search",label:"Search",icon:"search"},
  {href:"/demo/meals",label:"Meal log",icon:"meal"},
  {href:"/demo/forecasts",label:"Forecasts",icon:"chart"},
  {href:"/demo/sessions",label:"Sessions",icon:"nutrition"},
] as const;

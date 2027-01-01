export const SITE_URL = "https://anticode.hu";
export const SITE_EMAIL = "info@anticode.hu";
export const SITE_NAME = "AntiCode";

export const DEFAULT_TITLE =
  "AntiCode — Weboldalak a vállalkozásodhoz és a keretedhez igazítva";

export const DEFAULT_DESCRIPTION =
  "Weboldal készítés, egyedi rendszerek és karbantartás — a koncepció főoldalán részletesen.";

export function absoluteUrl(path = "/") {
  if (!path || path === "/") return SITE_URL;
  return `${SITE_URL}${path.startsWith("/") ? path : `/${path}`}`;
}
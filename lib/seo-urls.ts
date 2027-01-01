import { SITE_URL } from "./site";

/** Public paths crawled by the SEO monitor (single-page koncepció). */
export function getMonitoredPaths(): string[] {
  return ["/"];
}

export function getMonitoredUrls(baseUrl = SITE_URL): string[] {
  const origin = baseUrl.replace(/\/$/, "");
  return getMonitoredPaths().map((p) =>
    p === "/" ? `${origin}/` : `${origin}${p}`
  );
}

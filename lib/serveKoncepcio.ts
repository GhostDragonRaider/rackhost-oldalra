import fs from "fs";
import path from "path";
import type { ServerResponse } from "http";

const KONCEPCIO_PATH = path.join(
  process.cwd(),
  "public",
  "anticode-koncepcio.html"
);

export function readKoncepcioHtml(): string {
  return fs.readFileSync(KONCEPCIO_PATH, "utf8");
}

export function writeKoncepcioHtmlResponse(res: ServerResponse) {
  const html = readKoncepcioHtml();
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader(
    "Cache-Control",
    "public, s-maxage=60, stale-while-revalidate=300"
  );
  res.write(html);
  res.end();
}
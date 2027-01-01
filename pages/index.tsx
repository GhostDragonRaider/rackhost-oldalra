import type { GetServerSideProps } from "next";
import fs from "fs";
import path from "path";

const KONCEPCIO_PATH = path.join(
  process.cwd(),
  "public",
  "anticode-koncepcio.html"
);

/**
 * A főoldal a koncepció HTML-t szolgálja ki változtatás nélkül (pontos külső).
 * A többi útvonal (/arak, /admin, …) továbbra is a Next.js alkalmazásban fut.
 */
export const getServerSideProps: GetServerSideProps = async ({ res }) => {
  const html = fs.readFileSync(KONCEPCIO_PATH, "utf8");
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader(
    "Cache-Control",
    "public, s-maxage=60, stale-while-revalidate=300"
  );
  res.write(html);
  res.end();
  return { props: {} };
};

export default function Home() {
  return null;
}
import Head from "next/head";

/** Ismeretlen útvonalak — vissza a koncepció főoldalra. */
export default function Custom404() {
  return (
    <>
      <Head>
        <title>AntiCode</title>
        <meta httpEquiv="refresh" content="0; url=/" />
        <meta name="robots" content="noindex" />
        <link rel="canonical" href="https://anticode.hu/" />
      </Head>
      <p style={{ padding: "2rem", fontFamily: "sans-serif" }}>
        <a href="/">Tovább a főoldalra</a>
      </p>
    </>
  );
}
import Head from "next/head";
import Link from "next/link";
import type { NextPageContext } from "next";

type Props = { statusCode?: number };

function ErrorPage({ statusCode }: Props) {
  const code = statusCode || 500;
  return (
    <>
      <Head>
        <title>{code} | AntiCode</title>
        <meta name="robots" content="noindex" />
      </Head>
      <main className="site-error">
        <p className="site-error-code">{code}</p>
        <h1>Valami hiba történt</h1>
        <p>
          {code >= 500
            ? "Szerverhiba — próbáld újra később, vagy írj: info@anticode.hu"
            : "A kért oldal nem érhető el."}
        </p>
        <Link href="/">Vissza a főoldalra</Link>
      </main>
    </>
  );
}

ErrorPage.getInitialProps = ({ res, err }: NextPageContext) => {
  const statusCode = res?.statusCode || err?.statusCode || 500;
  return { statusCode };
};

export default ErrorPage;
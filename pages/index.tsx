import type { GetServerSideProps } from "next";
import { writeKoncepcioHtmlResponse } from "../lib/serveKoncepcio";

/** Publikus főoldal: a koncepció HTML változatlanul. */
export const getServerSideProps: GetServerSideProps = async ({ res }) => {
  writeKoncepcioHtmlResponse(res);
  return { props: {} };
};

export default function Home() {
  return null;
}
import type { AppProps } from "next/app";
import { useLayoutEffect } from "react";
import { useRouter } from "next/router";
import "../styles/globals.scss";
import "../styles/admin.scss";
import "../styles/cv.scss";
import "../styles/lab.scss";
import AnalyticsBeacon from "../components/AnalyticsBeacon";
import { AuthProvider } from "../components/auth_context";

export default function App({ Component, pageProps }: AppProps) {
  const router = useRouter();
  const isAdminPage =
    router.pathname === "/admin" || router.pathname.startsWith("/admin/");

  useLayoutEffect(() => {
    document.body.classList.toggle("admin-active", isAdminPage);
    return () => {
      document.body.classList.remove("admin-active");
    };
  }, [isAdminPage]);

  return (
    <AuthProvider>
      <Component {...pageProps} />
      {!isAdminPage && <AnalyticsBeacon />}
    </AuthProvider>
  );
}
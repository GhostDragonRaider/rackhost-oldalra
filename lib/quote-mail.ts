import nodemailer from "nodemailer";

export type MailProfile = {
  host: string;
  port: number;
  secure: boolean;
  user: string;
  pass: string;
  from: string;
};

function stripQuotes(v: string | undefined): string {
  const s = String(v || "").trim();
  if (
    (s.startsWith('"') && s.endsWith('"')) ||
    (s.startsWith("'") && s.endsWith("'"))
  ) {
    return s.slice(1, -1);
  }
  return s;
}

function profiles(): MailProfile[] {
  const list: MailProfile[] = [];

  const mainPass = process.env.SMTP_PASS?.trim();
  const mainUser =
    process.env.SMTP_USER?.trim() ||
    stripQuotes(process.env.SMTP_FROM)?.match(/<([^>]+)>/)?.[1] ||
    process.env.SMTP_USER;
  if (mainPass && mainUser) {
    list.push({
      host: process.env.SMTP_HOST || "smtp.rackhost.hu",
      port: Number(process.env.SMTP_PORT || 587),
      secure: process.env.SMTP_SECURE === "true",
      user: mainUser,
      pass: mainPass,
      from:
        stripQuotes(process.env.SMTP_FROM) ||
        `AntiCode <${mainUser}>`,
    });
  }

  const outreachPass = process.env.OUTREACH_SMTP_PASS?.trim();
  const outreachUser = process.env.OUTREACH_SMTP_USER?.trim();
  if (outreachPass && outreachUser) {
    list.push({
      host: process.env.OUTREACH_SMTP_HOST || "smtp.rackhost.hu",
      port: Number(process.env.OUTREACH_SMTP_PORT || 587),
      secure: false,
      user: outreachUser,
      pass: outreachPass,
      from:
        stripQuotes(process.env.OUTREACH_SMTP_FROM) ||
        `AntiCode <${outreachUser}>`,
    });
  }

  return list;
}

export async function sendQuoteEmail(opts: {
  to: string;
  replyTo: string;
  subject: string;
  text: string;
}): Promise<void> {
  const candidates = profiles();
  if (!candidates.length) {
    throw new Error("SMTP_NOT_CONFIGURED");
  }

  let lastErr: unknown;
  for (const profile of candidates) {
    const transporter = nodemailer.createTransport({
      host: profile.host,
      port: profile.port,
      secure: profile.secure,
      auth: { user: profile.user, pass: profile.pass },
    });

    try {
      await transporter.sendMail({
        from: profile.from.replace(/^AntiCode/i, "AntiCode ajánlatkérés"),
        to: opts.to,
        replyTo: opts.replyTo,
        subject: opts.subject,
        text: opts.text,
      });
      return;
    } catch (err) {
      lastErr = err;
      const code = (err as { code?: string }).code;
      if (code === "EAUTH" && candidates.length > 1) {
        console.warn(
          `[quote-mail] SMTP auth failed for ${profile.user}, trying fallback`
        );
        continue;
      }
      throw err;
    }
  }

  throw lastErr;
}
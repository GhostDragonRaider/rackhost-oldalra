import type { NextApiRequest, NextApiResponse } from "next";
import nodemailer from "nodemailer";

type Body = {
  service?: string;
  name?: string;
  email?: string;
  phone?: string;
  website?: string;
  budget?: string;
  message?: string;
  company?: string;
};

const DEFAULT_TO = "sancii5427@gmail.com";

function bad(res: NextApiResponse, status: number, error: string) {
  return res.status(status).json({ ok: false, error });
}

export default async function handler(
  req: NextApiRequest,
  res: NextApiResponse
) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return bad(res, 405, "Csak POST kérés engedélyezett.");
  }

  const body = (req.body || {}) as Body;

  if (body.company && String(body.company).trim()) {
    return res.status(200).json({ ok: true });
  }

  const service = String(body.service || "").trim();
  const name = String(body.name || "").trim();
  const email = String(body.email || "").trim();
  const phone = String(body.phone || "").trim();
  const website = String(body.website || "").trim();
  const budget = String(body.budget || "").trim();
  const message = String(body.message || "").trim();

  if (service.length < 2 || service.length > 120) {
    return bad(res, 400, "Válassz egy szolgáltatási irányt.");
  }
  if (name.length < 2 || name.length > 100) {
    return bad(res, 400, "Add meg a neved (legalább 2 karakter).");
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || email.length > 254) {
    return bad(res, 400, "Érvényes e-mail címet adj meg.");
  }
  if (message.length < 10 || message.length > 2000) {
    return bad(res, 400, "Írj röviden a projektről (legalább 10 karakter).");
  }
  if (phone.length > 40 || website.length > 200 || budget.length > 120) {
    return bad(res, 400, "Az egyik mező túl hosszú.");
  }

  const smtpPass = process.env.SMTP_PASS;
  const smtpUser = process.env.SMTP_USER || process.env.SMTP_FROM;
  if (!smtpPass || !smtpUser) {
    console.error("[quote] SMTP not configured");
    return bad(
      res,
      503,
      "Az ajánlatkérés átmenetileg nem elérhető. Írj a info@anticode.hu címre."
    );
  }

  const to =
    process.env.CONTACT_TO?.trim() ||
    process.env.QUOTE_TO?.trim() ||
    DEFAULT_TO;

  const lines = [
    `Szolgáltatás / téma: ${service}`,
    `Név: ${name}`,
    `E-mail: ${email}`,
  ];
  if (phone) lines.push(`Telefon: ${phone}`);
  if (website) lines.push(`Weboldal: ${website}`);
  if (budget) lines.push(`Keret: ${budget}`);
  lines.push("", "Kérés / részletek:", message);

  const transporter = nodemailer.createTransport({
    host: process.env.SMTP_HOST || "smtp.rackhost.hu",
    port: Number(process.env.SMTP_PORT || 587),
    secure: process.env.SMTP_SECURE === "true",
    auth: { user: smtpUser, pass: smtpPass },
  });

  const from =
    process.env.SMTP_FROM ||
    `AntiCode ajánlatkérés <${smtpUser}>`;

  try {
    await transporter.sendMail({
      from,
      to,
      replyTo: email,
      subject: `AntiCode — Ajánlatkérés — ${service}`,
      text: lines.join("\n"),
    });

    return res.status(200).json({
      ok: true,
      message:
        "Ajánlatkérésed elküldve. Köszönöm — egy munkanapon belül jelentkezem.",
    });
  } catch (err) {
    console.error("[quote] SMTP error:", err);
    return bad(
      res,
      502,
      "Nem sikerült elküldeni. Próbáld újra, vagy írj a info@anticode.hu címre."
    );
  }
}
import type { NextApiRequest, NextApiResponse } from "next";
import { sendQuoteEmail } from "../../lib/quote-mail";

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

function mailConfigured(): boolean {
  return Boolean(
    process.env.SMTP_PASS?.trim() ||
      process.env.OUTREACH_SMTP_PASS?.trim()
  );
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
  const budgetRaw = String(body.budget || "").trim();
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
  if (phone.length > 40 || website.length > 200) {
    return bad(res, 400, "Az egyik mező túl hosszú.");
  }

  let budget = "";
  if (budgetRaw) {
    const compact = budgetRaw.replace(/\s/g, "");
    if (/[.,]/.test(compact)) {
      return bad(
        res,
        400,
        "A keret csak egész szám lehet, tizedesjegy nélkül."
      );
    }
    const digits = compact.replace(/\D/g, "");
    if (!digits || !/^\d+$/.test(digits) || digits.length > 15) {
      return bad(
        res,
        400,
        "A keret csak egész szám lehet, tizedesjegy nélkül."
      );
    }
    budget = digits.replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  }

  if (!mailConfigured()) {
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

  try {
    await sendQuoteEmail({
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
import { NextResponse } from "next/server";
import { sb, PROJECT_ID } from "../../../../lib/booking";
import { isAdmin, unauthorized } from "../../../../lib/admin";

export const dynamic = "force-dynamic";

export async function GET(request) {
  if (!isAdmin(request)) return unauthorized();
  const { searchParams } = new URL(request.url);
  const date = searchParams.get("date") || new Date().toISOString().slice(0, 10);
  const rows = await sb(
    `appointments?project_id=eq.${PROJECT_ID}&appointment_date=eq.${date}&order=appointment_time.asc&select=*,staff(name,gender_type)`
  );
  return NextResponse.json({ appointments: rows || [] });
}

export async function PATCH(request) {
  if (!isAdmin(request)) return unauthorized();
  const { id, status } = await request.json();
  if (!id || !status) return NextResponse.json({ error: "id ve status gerekli." }, { status: 400 });
  await sb(`appointments?id=eq.${id}&project_id=eq.${PROJECT_ID}`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
  return NextResponse.json({ ok: true });
}

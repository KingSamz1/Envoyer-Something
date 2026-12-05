import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

const SUPABASE_URL = Deno.env.get("SUPABASE_URL")!;
const SERVICE_ROLE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const BUCKET = "traveller-verification-private";

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") {
    return new Response(JSON.stringify({ error: "Method not allowed" }), { status: 405, headers: { "Content-Type": "application/json" } });
  }
  if (!SUPABASE_URL || !SERVICE_ROLE_KEY) {
    console.error("Missing Supabase service environment variables");
    return new Response(JSON.stringify({ error: "Retention worker is not configured" }), { status: 500, headers: { "Content-Type": "application/json" } });
  }

  const supabase = createClient(SUPABASE_URL, SERVICE_ROLE_KEY, { auth: { persistSession: false, autoRefreshToken: false } });
  const body = await req.json().catch(() => ({}));
  const testMode = body?.test_mode === true;
  const today = new Date().toISOString().slice(0, 10);
  const { data: due, error: queryError } = await supabase
    .from("envoyersomething_traveller_verifications")
    .select("id,traveller_listing_id,document_object_path,profile_photo_object_path,retention_until,dispute_hold,retention_test_record")
    .lt("retention_until", today).eq("dispute_hold", false)
    .eq("retention_test_record", testMode).limit(100);

  if (queryError) {
    console.error("Could not load retention candidates", queryError);
    return new Response(JSON.stringify({ error: "Could not load retention candidates" }), { status: 500, headers: { "Content-Type": "application/json" } });
  }

  let deleted = 0;
  let heldOrFailed = 0;
  const failures: string[] = [];

  for (const record of due ?? []) {
    const { data: current, error: checkError } = await supabase
      .from("envoyersomething_traveller_verifications")
      .select("id,traveller_listing_id,document_object_path,profile_photo_object_path,retention_until,dispute_hold,retention_test_record")
      .eq("id", record.id).maybeSingle();

    if (checkError || !current || current.dispute_hold || current.retention_until >= today || current.retention_test_record !== testMode) {
      heldOrFailed++;
      continue;
    }

    const paths = [current.document_object_path, current.profile_photo_object_path].filter(Boolean);
    // Test fixtures deliberately contain no uploaded identity files. Never
    // touch Storage in test mode; only real records can remove real objects.
    if (!testMode) {
      const { error: storageError } = await supabase.storage.from(BUCKET).remove(paths);
      if (storageError) {
        heldOrFailed++;
        failures.push(String(current.id));
        console.error("Private document deletion failed; database record retained", current.id, storageError);
        continue;
      }
    }

    const { count: ackCount, error: ackError } = await supabase
      .from("envoyersomething_contact_acknowledgements").delete({ count: "exact" })
      .eq("traveller_listing_id", current.traveller_listing_id);

    if (ackError) {
      heldOrFailed++;
      failures.push(String(current.id));
      console.error("Acknowledgement cleanup failed; traveller record retained", current.id, ackError);
      continue;
    }

    const { error: listingError } = await supabase
      .from("envoyersomething_travellers").delete().eq("id", current.traveller_listing_id);

    if (listingError) {
      heldOrFailed++;
      failures.push(String(current.id));
      console.error("Traveller personal-data deletion failed", current.id, listingError);
      continue;
    }

    const { error: auditError } = await supabase.from("envoyersomething_retention_audit").insert({
      event_type: "traveller_personal_data_deleted",
      verification_record_id: current.id,
      retention_until: current.retention_until,
      document_objects_deleted: testMode ? 0 : paths.length,
      acknowledgement_rows_deleted: ackCount ?? 0,
      is_test_run: testMode,
    });

    if (auditError) {
      console.error("Personal data deleted but audit insert failed", current.id, auditError);
      failures.push(String(current.id));
    }
    deleted++;
  }

  return new Response(JSON.stringify({ mode: testMode ? "test" : "scheduled", checked: due?.length ?? 0, deleted, held_or_failed: heldOrFailed, audit_failures: failures.length }), {
    status: 200, headers: { "Content-Type": "application/json" },
  });
});

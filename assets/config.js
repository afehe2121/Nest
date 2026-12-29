/* Nest runtime configuration. Filled in at deploy time.
   The publishable key is public by design: row level security keeps every row
   readable only by the owner account. */
window.NEST_CONFIG = {
  supabaseUrl: "https://yowhwfblqurfdzvhpjvg.supabase.co",
  supabaseAnonKey: "sb_publishable_ELCNDCFVeNlfxQypbC7Iyg_BRAR6fna",
  /* The archive tables live in their own schema, next to another app's data. */
  dataSchema: "nest"
};

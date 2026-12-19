import { pgTable, uuid, jsonb } from "drizzle-orm/pg-core";
export const drafts = pgTable("drafts", {
  id: uuid("id").primaryKey(),
  data: jsonb("data").notNull(),
});

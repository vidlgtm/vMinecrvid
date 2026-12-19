import "@fontsource-variable/inter";
import "./globals.css";
export const metadata = {
  title: "vMinecrvid — Video Studio",
  description:
    "Direct original voxel adventures and export your story to Colab.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

import { SellerProducts } from "@/components/seller/SellerProducts";
import { RequireSeller } from "@/lib/auth/RequireSeller";

export default function SellerPage() {
  return (
    <RequireSeller>
      <SellerProducts />
    </RequireSeller>
  );
}

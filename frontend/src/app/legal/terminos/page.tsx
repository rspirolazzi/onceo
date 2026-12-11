import LegalDocument from "@/legal/LegalDocument";
import { getLegalOwner } from "@/legal/owner";
import { termsSections } from "@/legal/terms";

// The owner's details come from .env when the page is requested, not when the image is built
export const dynamic = "force-dynamic";

export default function TermsPage() {
    const owner = getLegalOwner();
    return <LegalDocument title="Términos y condiciones" owner={owner} sections={termsSections(owner)} />;
}

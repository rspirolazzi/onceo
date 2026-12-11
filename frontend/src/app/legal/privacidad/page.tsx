import LegalDocument from "@/legal/LegalDocument";
import { getLegalOwner } from "@/legal/owner";
import { privacySections } from "@/legal/privacy";

// The owner's details come from .env when the page is requested, not when the image is built
export const dynamic = "force-dynamic";

export default function PrivacyPage() {
    const owner = getLegalOwner();
    return <LegalDocument title="Privacidad y uso de datos" owner={owner} sections={privacySections(owner)} />;
}

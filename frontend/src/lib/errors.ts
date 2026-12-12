/** The server's message for a failed request, if it sent one in Spanish for the user (contracts/api.md). */
export function serverMessage(error: unknown, fallback: string): string {
    const detail = (error as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;
    return typeof detail === "string" && detail.trim() ? detail : fallback;
}

/** Status of a failed request, or undefined when the server did not answer. */
export function statusOf(error: unknown): number | undefined {
    return (error as { response?: { status?: number } })?.response?.status;
}

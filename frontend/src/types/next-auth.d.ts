import "next-auth";

declare module "next-auth" {
    interface Session {
        user: {
            name?: string | null;
            email?: string | null;
            /** The account exists in Onceo */
            registered: boolean;
            /** It accepted the current version of the terms */
            accepted: boolean;
            /** Uploaded their own photo (never Google's) */
            hasPhoto: boolean;
            /** Token for the backend */
            jwt: string;
        };
    }
}

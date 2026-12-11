export type Account = {
    _id: string;
    provider: string;
    id: string;
    email: string;
    name: string;
    age?: number;
    acceptance?: { version: string; accepted_at: string } | null;
    accepted: boolean;
    has_photo: boolean;
    created_at?: string;
};

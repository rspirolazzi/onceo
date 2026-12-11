import type { NextRequest } from 'next/server';
import { getToken } from 'next-auth/jwt';
import { apiBackend } from '@/lib/backend';

/** Deletes teams, photo and account, in that order (research R9). If a step fails the account is kept,
 * so the deletion can be repeated. */
export async function DELETE(request: NextRequest) {
    const session = await getToken({ req: request, secret: process.env.NEXTAUTH_SECRET });
    if (typeof session?.jwt !== 'string') return Response.json({ detail: 'Ingresá para borrar tu cuenta.' }, { status: 401 });
    const headers = { Authorization: `Bearer ${session.jwt}` };

    const step = async (url: string, done: number[]) => {
        try {
            const response = await apiBackend.request({ method: 'delete', url, headers, validateStatus: () => true });
            return done.includes(response.status);
        } catch {
            return false;
        }
    };

    // Without an account there are no teams. 404 on the account means it was already deleted.
    if (session.accountId && !(await step('/my-team/teams', [204]))) return failed();
    if (!(await step('/users/me', [204, 404]))) return failed();
    return new Response(null, { status: 204 });
}

function failed() {
    return Response.json({ detail: 'No pudimos borrar todo. Tu cuenta sigue: probá de nuevo en unos minutos.' }, { status: 502 });
}

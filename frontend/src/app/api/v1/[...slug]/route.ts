import type { NextRequest } from 'next/server';
import { getToken } from 'next-auth/jwt';
import { apiBackend } from '@/lib/backend';

type Method = 'get' | 'post' | 'put' | 'delete' | 'patch';
type Params = { params: Promise<{ slug: string[] }> };

// Cookies and other browser headers stay in the web
const FORWARDED_HEADERS = ['authorization', 'content-type', 'accept'];

/** Bearer token for the backend: the one sent by the page, or the one in the session cookie (for <img>). */
async function authorization(request: NextRequest) {
    const sent = request.headers.get('authorization');
    if (sent) return sent;
    const session = await getToken({ req: request, secret: process.env.NEXTAUTH_SECRET });
    return typeof session?.jwt === 'string' ? `Bearer ${session.jwt}` : undefined;
}

export async function proxy(method: Method, request: NextRequest, { params }: Params) {
    const { slug } = await params;
    const path = (Array.isArray(slug) ? slug : [slug]).map(encodeURIComponent).join('/');
    const query = new URL(request.url).search;

    const headers: Record<string, string> = {};
    for (const name of FORWARDED_HEADERS) {
        const value = request.headers.get(name);
        if (value) headers[name] = value;
    }
    const bearer = await authorization(request);
    if (bearer) headers.authorization = bearer;

    const body = ['get', 'delete'].includes(method) ? undefined : Buffer.from(await request.arrayBuffer());

    try {
        const response = await apiBackend.request({
            method,
            url: `/${path}${query}`,
            data: body,
            headers,
            responseType: 'arraybuffer',
            transformRequest: [(data: any) => data],
            validateStatus: () => true,
        });
        const type = response.headers['content-type'];
        const empty = response.status === 204 || response.status === 304;
        return new Response(empty ? null : response.data, {
            status: response.status,
            headers: type ? { 'Content-Type': String(type) } : undefined,
        });
    } catch {
        return Response.json({ detail: 'El servidor no está disponible.' }, { status: 502 });
    }
}

export const GET = (request: NextRequest, context: Params) => proxy('get', request, context);
export const POST = (request: NextRequest, context: Params) => proxy('post', request, context);
export const PUT = (request: NextRequest, context: Params) => proxy('put', request, context);
export const PATCH = (request: NextRequest, context: Params) => proxy('patch', request, context);
export const DELETE = (request: NextRequest, context: Params) => proxy('delete', request, context);

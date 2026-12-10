import { apiBackend } from '@/lib/backend';

function buildQueryString(url: string): string {
    const queryParams = new URL(url).searchParams;
    return queryParams.toString() ? `?${queryParams.toString()}` : '';
}

async function handleRequest(
    method: 'get' | 'post' | 'put' | 'delete' | 'patch',
    request: Request,
    params: Promise<{ slug: string }>
) {
    const { slug } = await params;
    const path = Array.isArray(slug) ? slug.join('/') : slug;
    const queryString = buildQueryString(request.url!);
    const body = !['delete', 'get'].includes(method) ? await request.json() : undefined;

    // Extraer los encabezados de la solicitud original
    const headers: Record<string, string> = {};
    request.headers.forEach((value, key) => {
        headers[key] = value;
    });

    try {
        const response = await apiBackend.request({
            method,
            url: `/${path}${queryString}`,
            data: body,
            headers
        })
        return new Response(JSON.stringify(response.data), {
            status: response.status,
            headers: { 'Content-Type': 'application/json' },
        });
    } catch (error: any) {
        return new Response(JSON.stringify({ error: error.message }), {
            status: error.response?.status || 500,
            headers: { 'Content-Type': 'application/json' },
        });
    }
}

export async function GET(request: Request, { params }: { params: Promise<{ slug: string }> }) {
    return handleRequest('get', request, params);
}

export async function POST(request: Request, { params }: { params: Promise<{ slug: string }> }) {
    return handleRequest('post', request, params);
}

export async function PUT(request: Request, { params }: { params: Promise<{ slug: string }> }) {
    return handleRequest('put', request, params);
}

export async function PATCH(request: Request, { params }: { params: Promise<{ slug: string }> }) {
    return handleRequest('patch', request, params);
}

export async function DELETE(request: Request, { params }: { params: Promise<{ slug: string }> }) {
    return handleRequest('delete', request, params);
}
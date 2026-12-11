import type { NextRequest } from 'next/server';
import { proxy, type Params } from '@/lib/proxy';

export const GET = (request: NextRequest, context: Params) => proxy('get', request, context);
export const POST = (request: NextRequest, context: Params) => proxy('post', request, context);
export const PUT = (request: NextRequest, context: Params) => proxy('put', request, context);
export const PATCH = (request: NextRequest, context: Params) => proxy('patch', request, context);
export const DELETE = (request: NextRequest, context: Params) => proxy('delete', request, context);

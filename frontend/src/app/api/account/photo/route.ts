import type { NextRequest } from 'next/server';
import { proxy } from '@/lib/proxy';

// The file goes as it is: user_api checks it, resizes it and removes its metadata
const photo = { params: Promise.resolve({ slug: ['users', 'me', 'photo'] }) };

export const GET = (request: NextRequest) => proxy('get', request, photo);
export const PUT = (request: NextRequest) => proxy('put', request, photo);
export const DELETE = (request: NextRequest) => proxy('delete', request, photo);

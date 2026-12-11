'use client';

import React, { useEffect, useState } from 'react';
import { Card } from 'react-bootstrap';
import { apiFrontend } from '@/lib/frontend';
import type { Account } from '@/models/user';
import PlayerSymbol from './PlayerSymbol';

export default function Profile() {
    const [account, setAccount] = useState<Account | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function fetchAccount() {
            try {
                setAccount((await apiFrontend.get<Account>('/users/me')).data);
            } catch {
                setAccount(null);
            }
            setLoading(false);
        }
        fetchAccount();
    }, []);

    if (loading) return <p className="pt-4">Cargando perfil…</p>;

    if (!account) return <p className="pt-4">No iniciaste sesión.</p>;

    return (
        <div style={{ maxWidth: "36rem" }}>
            <h1>Tu perfil</h1>
            <Card>
                <Card.Body className="d-flex align-items-center gap-3">
                    <PlayerSymbol />
                    <div>
                        <p className="h4 mb-1">{account.name}</p>
                        <p className="mb-0">{account.email}</p>
                        {account.age !== undefined && <p className="mb-0">{account.age} años</p>}
                    </div>
                </Card.Body>
            </Card>
        </div>
    );
}

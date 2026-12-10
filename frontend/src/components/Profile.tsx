'use client';

import React, { useEffect, useState } from 'react';
import { getSession } from 'next-auth/react';
import { Container, Row, Col, Image, Card } from 'react-bootstrap';
import { User } from '@/models/user';

export default function Profile() {
    const [user, setUser] = useState<User | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function fetchUser() {
            const session = await getSession();
            if (session?.user) {
                setUser(session.user as User);
            }
            setLoading(false);
        }
        fetchUser();
    }, []);

    if (loading) return <p className="pt-4">Cargando perfil…</p>;

    if (!user) return <p className="pt-4">No iniciaste sesión.</p>;

    return (
        <Container className="mt-5">
            <Row className="justify-content-center">
                <Col md={6}>
                    <Card>
                        <Card.Body className="text-center">
                            {user.image && (
                                <Image
                                    src={user.image}
                                    alt=""
                                    roundedCircle
                                    style={{ width: '150px', height: '150px' }}
                                />
                            )}
                            <h1 className="h3 mt-3 mb-2">{user.name}</h1>
                            <p className="mb-0">{user.email}</p>
                        </Card.Body>
                    </Card>
                </Col>
            </Row>
        </Container>
    );
}

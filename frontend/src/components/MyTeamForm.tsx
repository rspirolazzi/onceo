import React from "react";
import { useForm } from "react-hook-form";
import { Form, Button } from "react-bootstrap";
import { MyTeam } from "../../models/MyTeams";

interface MyTeamFormProps {
    onSave: (data: any) => void;
    onCancel: () => void;
}

export default function MyTeamForm({ onSave, onCancel }: MyTeamFormProps) {
    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm<MyTeam>();

    const onSubmit = (data: any) => {
        onSave(data);
    };

    return (
        <Form onSubmit={handleSubmit(onSubmit)}>
            <Form.Group controlId="teamName">
                <Form.Label>Nombre del equipo</Form.Label>
                <Form.Control
                    type="text"
                    {...register("name", {
                        required: "El nombre es obligatorio",
                        minLength: {
                            value: 3,
                            message: "El nombre debe tener al menos 3 caracteres",
                        },
                        pattern: {
                            value: /^[a-zA-Z0-9\s]+$/,
                            message: "El nombre solo puede tener letras sin tilde, números y espacios",
                        },
                    })}
                    isInvalid={!!errors.name}
                />
                <Form.Control.Feedback type="invalid">
                    {errors.name?.message}
                </Form.Control.Feedback>
            </Form.Group>

            <Form.Group controlId="teamActive" className="mt-3">
                <Form.Check
                    type="switch"
                    label="Activo"
                    defaultChecked
                    {...register("active")}
                />
            </Form.Group>

            <div className="mt-4">
                <Button variant="primary" type="submit">
                    Crear equipo
                </Button>
                <Button variant="outline-dark" className="ms-2" onClick={onCancel}>
                    Cancelar
                </Button>
            </div>
        </Form>
    );
}

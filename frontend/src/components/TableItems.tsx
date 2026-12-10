'use client';
import React from "react";
import { useReactTable, getCoreRowModel, getSortedRowModel, getFilteredRowModel, flexRender, ColumnDef, ColumnFiltersState, SortingState } from "@tanstack/react-table";
import { Table, Form } from "react-bootstrap";

type TableItemsProps<T> = {
    cols: ColumnDef<T>[];
    data: T[];
    selectedRowIds?: string[];
    onRowSelect?: (row: T) => void; // Sin esta función, la tabla es solo de lectura
    selectionLimit?: number;
};

export default function TableItems<T extends { id?: number | string }>({ cols, data, selectedRowIds = [], onRowSelect, selectionLimit }: TableItemsProps<T>) {
    const [sorting, setSorting] = React.useState<SortingState>([]);
    const [columnFilters, setColumnFilters] = React.useState<ColumnFiltersState>([]);

    const table = useReactTable({
        data,
        columns: cols,
        state: { sorting, columnFilters },
        onSortingChange: setSorting,
        onColumnFiltersChange: setColumnFilters,
        getCoreRowModel: getCoreRowModel(),
        getSortedRowModel: getSortedRowModel(),
        getFilteredRowModel: getFilteredRowModel(),
    });

    const limitReached = selectionLimit !== undefined && selectedRowIds.length >= selectionLimit;

    return (
        <div className="tabla-marco">
            <Table striped>
                <thead>
                    {table.getHeaderGroups().map((headerGroup) => (
                        <tr key={headerGroup.id}>
                            {onRowSelect && <th><span className="visually-hidden">Elegir</span></th>}
                            {headerGroup.headers.map((header) => {
                                const titulo = flexRender(header.column.columnDef.header, header.getContext());
                                const orden = header.column.getIsSorted();
                                return (
                                    <th
                                        key={header.id}
                                        aria-sort={orden === "asc" ? "ascending" : orden === "desc" ? "descending" : undefined}
                                    >
                                        {header.column.getCanSort() ? (
                                            <button type="button" className="boton-orden" onClick={header.column.getToggleSortingHandler()}>
                                                {titulo}{orden === "asc" ? " ↑" : orden === "desc" ? " ↓" : ""}
                                            </button>
                                        ) : titulo}
                                        {header.column.getCanFilter() && (
                                            <Form.Control
                                                size="sm"
                                                type="text"
                                                style={{ minWidth: "5rem" }}
                                                placeholder="Filtrar"
                                                aria-label={`Filtrar por ${header.column.columnDef.header}`}
                                                value={(header.column.getFilterValue() as string) || ""}
                                                onChange={(e) => header.column.setFilterValue(e.target.value)}
                                            />
                                        )}
                                    </th>
                                );
                            })}
                        </tr>
                    ))}
                </thead>
                <tbody>
                    {table.getRowModel().rows.map((row) => {
                        const isSelected = selectedRowIds.includes(String(row.original.id));
                        const isDisabled = limitReached && !isSelected;
                        const toggle = () => {
                            if (onRowSelect && !isDisabled) onRowSelect(row.original);
                        };
                        return (
                            <tr
                                key={row.id}
                                className={isSelected ? "fila-elegida" : undefined}
                                onClick={toggle}
                                style={onRowSelect ? { cursor: isDisabled ? "not-allowed" : "pointer" } : undefined}
                            >
                                {onRowSelect && (
                                    <td>
                                        <Form.Check
                                            type="checkbox"
                                            aria-label="Elegir"
                                            checked={isSelected}
                                            disabled={isDisabled}
                                            onClick={(e) => e.stopPropagation()}
                                            onChange={toggle}
                                        />
                                    </td>
                                )}
                                {row.getVisibleCells().map((cell) => (
                                    <td key={cell.id}>{flexRender(cell.column.columnDef.cell, cell.getContext())}</td>
                                ))}
                            </tr>
                        );
                    })}
                </tbody>
            </Table>
        </div>
    );
}

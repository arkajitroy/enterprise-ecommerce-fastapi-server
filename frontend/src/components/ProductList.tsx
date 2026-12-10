import { useState } from "react";
import { type Product } from "../api";
import { Badge } from "./ui/Badge";
import { Button } from "./ui/Button";
import { ConfirmModal } from "./ui/ConfirmModal";

interface ProductListProps {
    products: Product[];
    onEdit: (product: Product) => void;
    onDelete: (id: number) => void;
    isLoading?: boolean;
}

export default function ProductList({ products, onEdit, onDelete, isLoading }: ProductListProps) {
    const [deletingId, setDeletingId] = useState<number | null>(null);

    const productToDelete = products.find((p) => p.id === deletingId);

    const handleConfirmDelete = () => {
        if (deletingId !== null) {
            onDelete(deletingId);
            setDeletingId(null);
        }
    };

    if (isLoading && products.length === 0) {
        return (
            <div className="space-y-4" aria-busy="true" aria-label="Loading products">
                {[1, 2, 3].map((i) => (
                    <div
                        key={i}
                        className="h-28 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white/50 dark:bg-slate-900/50 p-5 animate-pulse"
                    />
                ))}
            </div>
        );
    }

    if (products.length === 0) {
        return (
            <div className="card-elevated rounded-2xl p-12 text-center backdrop-blur-md">
                <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 dark:bg-slate-800 text-slate-400 dark:text-slate-500 mb-3">
                    <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
                    </svg>
                </div>
                <h3 className="text-base font-semibold text-slate-900 dark:text-slate-100">No products found</h3>
                <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
                    Get started by adding your first product to the inventory using the form.
                </p>
            </div>
        );
    }

    return (
        <div className="space-y-4">
            <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
                    Products Inventory
                </h2>
                <Badge variant="neutral">{products.length} {products.length === 1 ? "item" : "items"}</Badge>
            </div>

            <div className="space-y-3" role="list">
                {products.map((product) => {
                    const isLowStock = product.quantity <= 3;
                    const isOutOfStock = product.quantity === 0;

                    return (
                        <div
                            key={product.id ?? product.name}
                            role="listitem"
                            className="group flex flex-col sm:flex-row sm:items-center justify-between gap-4 card-elevated rounded-2xl p-5 backdrop-blur-md transition-all duration-200 hover:-translate-y-0.5"
                        >
                            <div className="flex-1 space-y-1.5">
                                <div className="flex items-center gap-2.5 flex-wrap">
                                    <h3 className="font-semibold text-slate-900 dark:text-slate-100 text-base">
                                        {product.name}
                                    </h3>
                                    {isOutOfStock ? (
                                        <Badge variant="danger" dot>Out of stock</Badge>
                                    ) : isLowStock ? (
                                        <Badge variant="warning" dot>{product.quantity} in stock (Low)</Badge>
                                    ) : (
                                        <Badge variant="success" dot>{product.quantity} in stock</Badge>
                                    )}
                                </div>
                                <p className="text-sm text-slate-600 dark:text-slate-400 line-clamp-2 leading-relaxed">
                                    {product.description}
                                </p>
                                <div className="pt-1">
                                    <span className="text-lg font-bold tracking-tight text-slate-900 dark:text-slate-100">
                                        ${product.price.toFixed(2)}
                                    </span>
                                </div>
                            </div>

                            <div className="flex items-center gap-2 shrink-0 pt-2 sm:pt-0 border-t sm:border-t-0 border-slate-100 dark:border-slate-800">
                                <Button
                                    variant="outline"
                                    size="sm"
                                    onClick={() => onEdit(product)}
                                    aria-label={`Edit ${product.name}`}
                                >
                                    Edit
                                </Button>
                                <Button
                                    variant="danger"
                                    size="sm"
                                    onClick={() => {
                                        if (product.id !== undefined) {
                                            setDeletingId(product.id);
                                        }
                                    }}
                                    aria-label={`Delete ${product.name}`}
                                >
                                    Delete
                                </Button>
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Confirm Deletion Modal Dialog */}
            <ConfirmModal
                isOpen={deletingId !== null}
                title="Delete Product"
                description={`Are you sure you want to delete "${productToDelete?.name || "this product"}"? This action cannot be undone.`}
                confirmLabel="Delete Product"
                variant="danger"
                onConfirm={handleConfirmDelete}
                onClose={() => setDeletingId(null)}
            />
        </div>
    );
}

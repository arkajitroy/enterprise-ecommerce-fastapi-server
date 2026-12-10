import { useState } from "react";
import { type Product } from "../api";
import { Button } from "./ui/Button";

interface ProductFormProps {
    onSubmit: (product: Product) => void;
    onCancel?: () => void;
    initialProduct?: Product;
    isLoading?: boolean;
}

interface FormErrors {
    name?: string;
    price?: string;
    quantity?: string;
    description?: string;
}

export default function ProductForm({
    onSubmit,
    onCancel,
    initialProduct,
    isLoading = false,
}: ProductFormProps) {
    const [formData, setFormData] = useState<Product>(() => ({
        name: initialProduct?.name || "",
        price: initialProduct?.price ?? 0,
        description: initialProduct?.description || "",
        quantity: initialProduct?.quantity ?? 0,
    }));

    const [errors, setErrors] = useState<FormErrors>({});

    const validate = (): boolean => {
        const newErrors: FormErrors = {};
        if (!formData.name.trim()) {
            newErrors.name = "Product name is required.";
        }
        if (isNaN(formData.price) || formData.price <= 0) {
            newErrors.price = "Price must be greater than 0.";
        }
        if (isNaN(formData.quantity) || formData.quantity < 0) {
            newErrors.quantity = "Quantity must be 0 or more.";
        }
        if (!formData.description.trim()) {
            newErrors.description = "Description is required.";
        }

        setErrors(newErrors);
        return Object.keys(newErrors).length === 0;
    };

    const handleChange = (
        e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
    ) => {
        const { name, value } = e.target;
        setFormData((prev) => ({
            ...prev,
            [name]: name === "price" || name === "quantity" ? (value === "" ? 0 : parseFloat(value)) : value,
        }));

        if (errors[name as keyof FormErrors]) {
            setErrors((prev) => ({ ...prev, [name]: undefined }));
        }
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (validate()) {
            onSubmit(formData);
        }
    };

    return (
        <form
            onSubmit={handleSubmit}
            className="card-elevated rounded-2xl p-6 backdrop-blur-md space-y-5 animate-fade-in"
            noValidate
        >
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-4">
                <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
                    {initialProduct ? "Edit Product" : "Add New Product"}
                </h2>
                {initialProduct && onCancel && (
                    <Button variant="ghost" size="sm" onClick={onCancel} type="button">
                        Cancel Edit
                    </Button>
                )}
            </div>

            {/* Product Name */}
            <div>
                <label
                    htmlFor="product-name"
                    className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5"
                >
                    Product Name <span className="text-red-500">*</span>
                </label>
                <input
                    id="product-name"
                    type="text"
                    name="name"
                    value={formData.name}
                    onChange={handleChange}
                    placeholder="e.g. Ergonomic Keyboard"
                    aria-invalid={!!errors.name}
                    aria-describedby={errors.name ? "name-error" : undefined}
                    className={`w-full rounded-xl border bg-white/70 dark:bg-slate-900/70 px-3.5 py-2.5 text-sm text-slate-900 dark:text-slate-100 placeholder-slate-400 dark:placeholder-slate-500 transition focus:outline-none focus:ring-2 ${
                        errors.name
                            ? "border-red-500 focus:ring-red-500/30"
                            : "border-slate-200 dark:border-slate-800 focus:border-blue-500 focus:ring-blue-500/30"
                    }`}
                    required
                />
                {errors.name && (
                    <p id="name-error" className="mt-1.5 text-xs text-red-500 font-medium">
                        {errors.name}
                    </p>
                )}
            </div>

            {/* Price & Quantity Row */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                    <label
                        htmlFor="product-price"
                        className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5"
                    >
                        Price ($) <span className="text-red-500">*</span>
                    </label>
                    <input
                        id="product-price"
                        type="number"
                        name="price"
                        value={formData.price || ""}
                        onChange={handleChange}
                        placeholder="0.00"
                        step="0.01"
                        min="0"
                        aria-invalid={!!errors.price}
                        aria-describedby={errors.price ? "price-error" : undefined}
                        className={`w-full rounded-xl border bg-white/70 dark:bg-slate-900/70 px-3.5 py-2.5 text-sm text-slate-900 dark:text-slate-100 placeholder-slate-400 dark:placeholder-slate-500 transition focus:outline-none focus:ring-2 ${
                            errors.price
                                ? "border-red-500 focus:ring-red-500/30"
                                : "border-slate-200 dark:border-slate-800 focus:border-blue-500 focus:ring-blue-500/30"
                        }`}
                        required
                    />
                    {errors.price && (
                        <p id="price-error" className="mt-1.5 text-xs text-red-500 font-medium">
                            {errors.price}
                        </p>
                    )}
                </div>

                <div>
                    <label
                        htmlFor="product-quantity"
                        className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5"
                    >
                        Stock Quantity <span className="text-red-500">*</span>
                    </label>
                    <input
                        id="product-quantity"
                        type="number"
                        name="quantity"
                        value={formData.quantity}
                        onChange={handleChange}
                        placeholder="0"
                        min="0"
                        aria-invalid={!!errors.quantity}
                        aria-describedby={errors.quantity ? "quantity-error" : undefined}
                        className={`w-full rounded-xl border bg-white/70 dark:bg-slate-900/70 px-3.5 py-2.5 text-sm text-slate-900 dark:text-slate-100 placeholder-slate-400 dark:placeholder-slate-500 transition focus:outline-none focus:ring-2 ${
                            errors.quantity
                                ? "border-red-500 focus:ring-red-500/30"
                                : "border-slate-200 dark:border-slate-800 focus:border-blue-500 focus:ring-blue-500/30"
                        }`}
                        required
                    />
                    {errors.quantity && (
                        <p id="quantity-error" className="mt-1.5 text-xs text-red-500 font-medium">
                            {errors.quantity}
                        </p>
                    )}
                </div>
            </div>

            {/* Description */}
            <div>
                <label
                    htmlFor="product-description"
                    className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5"
                >
                    Description <span className="text-red-500">*</span>
                </label>
                <textarea
                    id="product-description"
                    name="description"
                    value={formData.description}
                    onChange={handleChange}
                    placeholder="Enter product description..."
                    rows={3}
                    aria-invalid={!!errors.description}
                    aria-describedby={errors.description ? "desc-error" : undefined}
                    className={`w-full rounded-xl border bg-white/70 dark:bg-slate-900/70 px-3.5 py-2.5 text-sm text-slate-900 dark:text-slate-100 placeholder-slate-400 dark:placeholder-slate-500 transition focus:outline-none focus:ring-2 ${
                        errors.description
                            ? "border-red-500 focus:ring-red-500/30"
                            : "border-slate-200 dark:border-slate-800 focus:border-blue-500 focus:ring-blue-500/30"
                    }`}
                    required
                />
                {errors.description && (
                    <p id="desc-error" className="mt-1.5 text-xs text-red-500 font-medium">
                        {errors.description}
                    </p>
                )}
            </div>

            {/* Actions */}
            <div className="pt-2 flex gap-3">
                <Button
                    type="submit"
                    variant="primary"
                    size="md"
                    isLoading={isLoading}
                    className="w-full"
                >
                    {initialProduct ? "Update Product" : "Add Product"}
                </Button>
            </div>
        </form>
    );
}

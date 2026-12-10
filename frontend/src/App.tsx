import { useCallback, useEffect, useState } from "react";
import {
  getProducts,
  createProduct,
  updateProduct,
  deleteProduct,
  type Product,
} from "./api";
import ProductForm from "./components/ProductForm";
import ProductList from "./components/ProductList";
import { Button } from "./components/ui/Button";

export default function App() {
  const [products, setProducts] = useState<Product[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editingProduct, setEditingProduct] = useState<Product | undefined>();
  const [message, setMessage] = useState<{
    type: "success" | "error";
    text: string;
  } | null>(null);

  // Manual reload trigger for event handlers
  const refreshProducts = useCallback(async () => {
    setIsLoading(true);
    try {
      const data = await getProducts();
      setProducts(data);
    } catch {
      setMessage({ type: "error", text: "Failed to refresh inventory" });
    } finally {
      setIsLoading(false);
    }
  }, []);

  const handleAddProduct = async (product: Product) => {
    setIsLoading(true);
    const newProduct = await createProduct(product);
    if (newProduct) {
      setProducts((prev) => [...prev, newProduct]);
      setMessage({
        type: "success",
        text: `Product "${newProduct.name}" created successfully!`,
      });
    } else {
      setMessage({ type: "error", text: "Failed to create product" });
    }
    setEditingProduct({
      name: "",
      description: "",
      price: 0,
      quantity: 0,
      id: 0,
    });
    setIsLoading(false);
  };

  const handleUpdateProduct = async (product: Product) => {
    if (!editingProduct?.id) return;
    setIsLoading(true);
    const updated = await updateProduct(editingProduct.id, product);
    if (updated) {
      setProducts((prev) =>
        prev.map((p) => (p.id === editingProduct.id ? updated : p)),
      );
      setEditingProduct(undefined);
      setMessage({
        type: "success",
        text: `Product "${updated.name}" updated successfully!`,
      });
    } else {
      setMessage({ type: "error", text: "Failed to update product" });
    }
    setIsLoading(false);
  };

  const handleDeleteProduct = async (id: number) => {
    setIsLoading(true);
    const success = await deleteProduct(id);
    if (success) {
      setProducts((prev) => prev.filter((p) => p.id !== id));
      setMessage({ type: "success", text: "Product deleted successfully!" });
    } else {
      setMessage({ type: "error", text: "Failed to delete product" });
    }
    setIsLoading(false);
  };

  // Auto dismiss messages after 3.5 seconds
  useEffect(() => {
    if (message) {
      const timer = setTimeout(() => setMessage(null), 3500);
      return () => clearTimeout(timer);
    }
  }, [message]);

  // Initial fetch on mount with proper cleanup
  useEffect(() => {
    let isMounted = true;
    getProducts()
      .then((data) => {
        if (isMounted) {
          setProducts(data);
        }
      })
      .catch(() => {
        if (isMounted) {
          setMessage({ type: "error", text: "Failed to load products" });
        }
      })
      .finally(() => {
        if (isMounted) {
          setIsLoading(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <main className="min-h-screen py-10 px-4 sm:px-6 lg:px-8 transition-colors">
      <div className="mx-auto max-w-5xl space-y-8">
        {/* Header Navbar */}
        <header className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-6">
          <div>
            <div className="flex items-center gap-3">
              <h1 className="text-3xl font-bold tracking-tight text-slate-900 dark:text-slate-100 sm:text-4xl">
                Product Manager
              </h1>
            </div>
            <p className="mt-1 text-sm sm:text-base text-slate-600 dark:text-slate-400">
              Streamlined inventory operations. Create, update, and manage
              products.
            </p>
          </div>
          <div className="flex items-center gap-3">
            <Button
              variant="ghost"
              size="sm"
              onClick={refreshProducts}
              isLoading={isLoading}
              aria-label="Refresh product inventory"
            >
              Refresh
            </Button>
          </div>
        </header>

        {/* Message Alert Banner */}
        {message && (
          <div
            role="status"
            aria-live="polite"
            className={`flex items-center justify-between rounded-xl px-4 py-3 text-sm font-medium border backdrop-blur-sm animate-fade-in ${
              message.type === "success"
                ? "bg-emerald-50 dark:bg-emerald-950/40 text-emerald-800 dark:text-emerald-200 border-emerald-200 dark:border-emerald-800/60"
                : "bg-rose-50 dark:bg-rose-950/40 text-rose-800 dark:text-rose-200 border-rose-200 dark:border-rose-800/60"
            }`}
          >
            <span>{message.text}</span>
            <button
              type="button"
              onClick={() => setMessage(null)}
              className="ml-4 text-xs font-bold opacity-70 hover:opacity-100 focus:outline-none"
              aria-label="Dismiss notification"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Main Content Grid */}
        <div className="grid gap-8 lg:grid-cols-3 items-start">
          {/* Form Section (key forces remount when switching editing product) */}
          <div className="lg:col-span-1">
            <ProductForm
              key={editingProduct?.id ?? "new"}
              onSubmit={editingProduct ? handleUpdateProduct : handleAddProduct}
              onCancel={() => setEditingProduct(undefined)}
              initialProduct={editingProduct}
              isLoading={isLoading}
            />
          </div>

          {/* Products List Section */}
          <div className="lg:col-span-2">
            <ProductList
              products={products}
              onEdit={setEditingProduct}
              onDelete={handleDeleteProduct}
              isLoading={isLoading}
            />
          </div>
        </div>
      </div>
    </main>
  );
}

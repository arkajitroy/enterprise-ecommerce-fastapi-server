const API_BASE_URL = "http://localhost:8000";

export interface Product {
  id?: number;
  name: string;
  price: number;
  description: string;
  quantity: number;
}

export interface ApiResponse<T> {
  data?: T;
  message?: string;
  error?: string;
}

// Get all products
export async function getProducts(): Promise<Product[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/products`);
    if (!response.ok) throw new Error("Failed to fetch products");
    const data = await response.json();
    return data.products || [];
  } catch (error) {
    console.error("Error fetching products:", error);
    return [];
  }
}

// Get single product by ID
export async function getProduct(id: number): Promise<Product | null> {
  try {
    const response = await fetch(`${API_BASE_URL}/products/${id}`);
    if (!response.ok) throw new Error("Failed to fetch product");
    const data = await response.json();
    return data.product || null;
  } catch (error) {
    console.error("Error fetching product:", error);
    return null;
  }
}

// Create new product
export async function createProduct(product: Product): Promise<Product | null> {
  try {
    const response = await fetch(`${API_BASE_URL}/products`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(product),
    });
    if (!response.ok) throw new Error("Failed to create product");
    const data = await response.json();
    return data.product || null;
  } catch (error) {
    console.error("Error creating product:", error);
    return null;
  }
}

// Update product
export async function updateProduct(
  id: number,
  product: Partial<Product>,
): Promise<Product | null> {
  try {
    const response = await fetch(`${API_BASE_URL}/products/${id}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(product),
    });
    if (!response.ok) throw new Error("Failed to update product");
    const data = await response.json();
    return data.product || null;
  } catch (error) {
    console.error("Error updating product:", error);
    return null;
  }
}

// Delete product
export async function deleteProduct(id: number): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/products/${id}`, {
      method: "DELETE",
    });
    if (!response.ok) throw new Error("Failed to delete product");
    return true;
  } catch (error) {
    console.error("Error deleting product:", error);
    return false;
  }
}

// Seed database
export async function seedDatabase(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/seed`, {
      method: "POST",
    });
    if (!response.ok) throw new Error("Failed to seed database");
    return true;
  } catch (error) {
    console.error("Error seeding database:", error);
    return false;
  }
}

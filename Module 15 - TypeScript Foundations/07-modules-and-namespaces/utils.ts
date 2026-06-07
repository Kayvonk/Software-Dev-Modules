// 15-07: Utility Module (utils.ts)
// This module exports typed utility functions demonstrating
// named exports, JSDoc, and real-world generic utilities.

// ─── deepClone<T> ─────────────────────────────────────────────────────────────
// Creates a deep copy of any JSON-serializable value.
// The generic T preserves the type through the clone operation.
// Limitation: does not support functions, Maps, Sets, or circular references.
/**
 * Creates a deep clone of a JSON-serializable value.
 * @param value - The value to clone
 * @returns A new independent copy of the value
 */
export function deepClone<T>(value: T): T {
  return JSON.parse(JSON.stringify(value));
}

// ─── groupBy<T> ───────────────────────────────────────────────────────────────
// Groups an array of objects by the value of a key.
// Returns a Record where each key maps to an array of matching items.
/**
 * Groups an array of items by the value of a specified key.
 * @param arr - The array to group
 * @param key - The key to group by (must be a key of T whose value is string or number)
 * @returns An object mapping each group key to an array of matching items
 */
export function groupBy<T>(
  arr: T[],
  key: keyof T
): Record<string, T[]> {
  return arr.reduce((groups, item) => {
    const groupKey = String(item[key]); // convert to string for use as object key
    if (!groups[groupKey]) {
      groups[groupKey] = [];
    }
    groups[groupKey].push(item);
    return groups;
  }, {} as Record<string, T[]>);
}

// ─── debounce ─────────────────────────────────────────────────────────────────
// Returns a new function that delays invoking `fn` until after `delay` ms
// have passed since the last invocation. Used to limit rapid-fire events
// like search-as-you-type or window resize handlers.
/**
 * Creates a debounced version of a function that delays invocation.
 * @param fn - The function to debounce
 * @param delay - Delay in milliseconds
 * @returns A debounced version of fn
 */
export function debounce<T extends (...args: any[]) => any>(
  fn: T,
  delay: number
): (...args: Parameters<T>) => void {
  let timeoutId: ReturnType<typeof setTimeout> | undefined;

  return function (...args: Parameters<T>): void {
    // Clear any pending invocation
    if (timeoutId !== undefined) {
      clearTimeout(timeoutId);
    }
    // Schedule a new invocation after the delay
    timeoutId = setTimeout(() => {
      fn(...args);
      timeoutId = undefined;
    }, delay);
  };
}

// ─── formatDate ───────────────────────────────────────────────────────────────
// Formats a Date object or ISO date string into a human-readable string.
// Supports different format styles.
type DateFormat = "short" | "long" | "relative" | "time";

/**
 * Formats a date into a human-readable string.
 * @param date - A Date object or ISO date string
 * @param format - The output format: "short", "long", "relative", or "time"
 * @returns A formatted date string
 */
export function formatDate(date: Date | string, format: DateFormat = "short"): string {
  const d = typeof date === "string" ? new Date(date) : date;

  if (isNaN(d.getTime())) {
    return "Invalid date";
  }

  switch (format) {
    case "short":
      // e.g., "May 21, 2026"
      return d.toLocaleDateString("en-US", {
        year: "numeric",
        month: "short",
        day: "numeric",
      });

    case "long":
      // e.g., "Wednesday, May 21, 2026"
      return d.toLocaleDateString("en-US", {
        weekday: "long",
        year: "numeric",
        month: "long",
        day: "numeric",
      });

    case "time":
      // e.g., "2:30 PM"
      return d.toLocaleTimeString("en-US", {
        hour: "numeric",
        minute: "2-digit",
        hour12: true,
      });

    case "relative": {
      // e.g., "2 minutes ago", "just now", "3 days ago"
      const now = Date.now();
      const diffMs = now - d.getTime();
      const diffSeconds = Math.floor(diffMs / 1000);
      const diffMinutes = Math.floor(diffSeconds / 60);
      const diffHours = Math.floor(diffMinutes / 60);
      const diffDays = Math.floor(diffHours / 24);

      if (diffSeconds < 30) return "just now";
      if (diffSeconds < 60) return `${diffSeconds} seconds ago`;
      if (diffMinutes < 60) return `${diffMinutes} minute${diffMinutes !== 1 ? "s" : ""} ago`;
      if (diffHours < 24) return `${diffHours} hour${diffHours !== 1 ? "s" : ""} ago`;
      if (diffDays < 30) return `${diffDays} day${diffDays !== 1 ? "s" : ""} ago`;
      return formatDate(d, "short"); // fall back to short format for older dates
    }
  }
}

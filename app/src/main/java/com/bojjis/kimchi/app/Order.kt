package com.bojjis.kimchi.app

import java.util.Locale

/**
 * Pure order logic for Bojji's Kimchi — a Kotlin port of the website's order-builder JS
 * (index.html: php(), orderText(), render()). Kept free of Android imports so it is unit-testable.
 */
object Order {

    const val EXTRA_PRICE = 25
    const val MIN_QTY = 1
    const val MAX_QTY = 99

    /** A dish with its internal name (matches the web `data-dish` values) and unit price in pesos. */
    data class Dish(val name: String, val price: Int)

    /** Dish options in the same order as the dish chips on the Order tab. */
    val DISHES: List<Dish> = listOf(
        Dish("Kimchi", 200),
        Dish("Fried Rice — Egg", 100),
        Dish("Fried Rice — Odeng", 100),
        Dish("Fried Rice — Tteokbokki", 100),
        Dish("Fried Rice — Korean Sausage", 100),
    )

    /** Extra topping names in the same order as the extra chips (matches web `data-extra`). */
    val EXTRAS: List<String> = listOf("Egg", "Odeng", "Tteokbokki", "Korean Sausage")

    val DEFAULT_DISH: Dish = DISHES[0]

    /** Pesos with thousands separators, e.g. 1200 -> "₱1,200" (same as the web php()). */
    fun php(amount: Int): String = "₱" + String.format(Locale.US, "%,d", amount)

    /** Price of the dish alone for [qty] units. */
    fun dishTotal(dish: Dish, qty: Int): Int = dish.price * safeQty(qty)

    /** Price of [extraCount] extra toppings for [qty] units (₱25 each, per unit). */
    fun extraTotal(qty: Int, extraCount: Int): Int = EXTRA_PRICE * extraCount * safeQty(qty)

    /** Grand total: dish + extras. */
    fun total(dish: Dish, qty: Int, extraCount: Int): Int =
        dishTotal(dish, qty) + extraTotal(qty, extraCount)

    /**
     * Summary box lines:
     *   "2× Kimchi — ₱400"
     *   "+ Odeng, Tteokbokki — ₱100"   (only when extras are selected)
     */
    fun summaryLines(dish: Dish, qty: Int, extras: List<String>): String {
        val q = safeQty(qty)
        val sb = StringBuilder()
        sb.append("${q}× ${dish.name} — ${php(dish.price * q)}")
        if (extras.isNotEmpty()) {
            sb.append("\n+ ${extras.joinToString(", ")} — ${php(EXTRA_PRICE * extras.size * q)}")
        }
        return sb.toString()
    }

    /** "Total: ₱300" — the summary total label. */
    fun summaryTotal(dish: Dish, qty: Int, extras: List<String>): String =
        "Total: ${php(total(dish, qty, extras.size))}"

    /**
     * Full shareable order text (same shape as the web orderText()):
     *   Bojji's Kimchi order
     *   2× Fried Rice — Egg — ₱200
     *   Extra toppings (Odeng, Tteokbokki) — ₱100
     *   Total: ₱300
     *   Thank you! 🌶️
     */
    fun orderText(dish: Dish, qty: Int, extras: List<String>): String {
        val q = safeQty(qty)
        val lines = mutableListOf<String>()
        lines.add("Bojji's Kimchi order")
        lines.add("${q}× ${dish.name} — ${php(dish.price * q)}")
        if (extras.isNotEmpty()) {
            lines.add("Extra toppings (${extras.joinToString(", ")}) — ${php(EXTRA_PRICE * extras.size * q)}")
        }
        lines.add("Total: ${php(total(dish, q, extras.size))}")
        lines.add("Thank you! 🌶️")
        return lines.joinToString("\n")
    }

    /** Quantity is never below 1 in the UI (web: Math.max(1, ...)). */
    private fun safeQty(qty: Int): Int = if (qty < MIN_QTY) MIN_QTY else qty
}

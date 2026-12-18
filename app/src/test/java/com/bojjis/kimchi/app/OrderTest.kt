package com.bojjis.kimchi.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class OrderTest {

    private val kimchi: Order.Dish = Order.DISHES[0]   // Kimchi — ₱200
    private val riceEgg: Order.Dish = Order.DISHES[1]  // Fried Rice — Egg — ₱100

    @Test
    fun defaultKimchiOne_hasExpectedSummaryAndTotal() {
        assertEquals("1× Kimchi — ₱200", Order.summaryLines(kimchi, 1, emptyList()))
        assertEquals("Total: ₱200", Order.summaryTotal(kimchi, 1, emptyList()))
    }

    @Test
    fun quantityMath_multipliesDishPrice() {
        assertEquals(400, Order.dishTotal(kimchi, 2))
        assertEquals("2× Kimchi — ₱400", Order.summaryLines(kimchi, 2, emptyList()))
        assertEquals("Total: ₱400", Order.summaryTotal(kimchi, 2, emptyList()))
    }

    @Test
    fun friedRiceWithExtras_qtyTwo_addsTwoExtrasPerUnit() {
        val extras = listOf("Odeng", "Tteokbokki")
        // 2 × ₱100 dish + 2 × 2 × ₱25 extras = ₱300
        assertEquals(100, Order.extraTotal(2, 2))
        assertEquals(300, Order.total(riceEgg, 2, extras.size))
        assertEquals("Total: ₱300", Order.summaryTotal(riceEgg, 2, extras))
        assertEquals(
            "2× Fried Rice — Egg — ₱200\n+ Odeng, Tteokbokki — ₱100",
            Order.summaryLines(riceEgg, 2, extras)
        )
    }

    @Test
    fun phpFormat_usesThousandsSeparators() {
        assertEquals("₱200", Order.php(200))
        assertEquals("₱1,200", Order.php(1200))
        assertEquals("₱0", Order.php(0))
        assertEquals("₱1,000,000", Order.php(1_000_000))
        assertEquals("₱1,200", Order.php(6 * 200))
        assertEquals("6× Kimchi — ₱1,200", Order.summaryLines(kimchi, 6, emptyList()))
        assertEquals("Total: ₱1,200", Order.summaryTotal(kimchi, 6, emptyList()))
    }

    @Test
    fun orderText_withoutExtras_exactString() {
        val expected = listOf(
            "Bojji's Kimchi order",
            "1× Kimchi — ₱200",
            "Total: ₱200",
            "Thank you! 🌶️"
        ).joinToString("\n")
        assertEquals(expected, Order.orderText(kimchi, 1, emptyList()))
    }

    @Test
    fun orderText_withExtras_exactString() {
        val expected = listOf(
            "Bojji's Kimchi order",
            "2× Fried Rice — Egg — ₱200",
            "Extra toppings (Odeng, Tteokbokki) — ₱100",
            "Total: ₱300",
            "Thank you! 🌶️"
        ).joinToString("\n")
        assertEquals(expected, Order.orderText(riceEgg, 2, listOf("Odeng", "Tteokbokki")))
    }

    @Test
    fun orderText_allExtrasOnKimchi() {
        val all = Order.EXTRAS
        // 1 × ₱200 + 1 × 4 × ₱25 = ₱300
        val expected = listOf(
            "Bojji's Kimchi order",
            "1× Kimchi — ₱200",
            "Extra toppings (Egg, Odeng, Tteokbokki, Korean Sausage) — ₱100",
            "Total: ₱300",
            "Thank you! 🌶️"
        ).joinToString("\n")
        assertEquals(expected, Order.orderText(kimchi, 1, all))
        assertEquals(
            "1× Kimchi — ₱200\n+ Egg, Odeng, Tteokbokki, Korean Sausage — ₱100",
            Order.summaryLines(kimchi, 1, all)
        )
        assertEquals("Total: ₱300", Order.summaryTotal(kimchi, 1, all))
    }

    @Test
    fun dishAndExtraCatalog_matchesWebContract() {
        assertEquals(Order.EXTRA_PRICE, 25)
        assertEquals(
            listOf(
                "Kimchi",
                "Fried Rice — Egg",
                "Fried Rice — Odeng",
                "Fried Rice — Tteokbokki",
                "Fried Rice — Korean Sausage"
            ),
            Order.DISHES.map { it.name }
        )
        assertEquals(listOf(200, 100, 100, 100, 100), Order.DISHES.map { it.price })
        assertEquals(listOf("Egg", "Odeng", "Tteokbokki", "Korean Sausage"), Order.EXTRAS)
        assertEquals("Kimchi", Order.DEFAULT_DISH.name)
        assertEquals(200, Order.DEFAULT_DISH.price)
    }

    @Test
    fun quantityBelowOne_isTreatedAsOne() {
        assertEquals("1× Kimchi — ₱200", Order.summaryLines(kimchi, 0, emptyList()))
        assertEquals(200, Order.total(kimchi, 0, 0))
        assertTrue(Order.orderText(kimchi, 0, emptyList()).contains("1× Kimchi — ₱200"))
    }

    @Test
    fun maxQuantityNinetyNine_pricesCorrectly() {
        // 99 × ₱200 = ₱19,800
        assertEquals("Total: ₱19,800", Order.summaryTotal(kimchi, Order.MAX_QTY, emptyList()))
        assertEquals("99× Kimchi — ₱19,800", Order.summaryLines(kimchi, 99, emptyList()))
    }
}

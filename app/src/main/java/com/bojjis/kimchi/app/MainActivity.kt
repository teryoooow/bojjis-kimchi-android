package com.bojjis.kimchi.app

import android.content.ActivityNotFoundException
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.net.Uri
import android.os.Bundle
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.isVisible
import com.bojjis.kimchi.app.databinding.ActivityMainBinding
import com.google.android.material.chip.Chip
import java.util.Calendar

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var prefs: SharedPreferences

    // Order builder state
    private var dish: Order.Dish = Order.DEFAULT_DISH
    private val extras = linkedSetOf<String>()
    private var qty: Int = Order.MIN_QTY

    private var currentTab: Int = R.id.nav_menu

    private val dishChips: List<Pair<Int, Order.Dish>> = listOf(
        R.id.chip_dish_kimchi to Order.DISHES[0],
        R.id.chip_dish_egg to Order.DISHES[1],
        R.id.chip_dish_odeng to Order.DISHES[2],
        R.id.chip_dish_tteok to Order.DISHES[3],
        R.id.chip_dish_sausage to Order.DISHES[4],
    )

    private val extraChips: List<Pair<Int, String>> = listOf(
        R.id.chip_extra_egg to Order.EXTRAS[0],
        R.id.chip_extra_odeng to Order.EXTRAS[1],
        R.id.chip_extra_tteok to Order.EXTRAS[2],
        R.id.chip_extra_sausage to Order.EXTRAS[3],
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        prefs = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)

        restoreOrder()
        applyOrderToViews()
        setupBottomNav()
        setupOrderControls()
        setupContactLinks()
        setupBackHandling()

        binding.sectionContact.txtFooter.text =
            getString(R.string.footer_fmt, Calendar.getInstance().get(Calendar.YEAR))

        render()
    }

    // ---------------------------------------------------------------- navigation

    private fun setupBottomNav() {
        binding.bottomNav.setOnItemSelectedListener { item ->
            when (item.itemId) {
                R.id.nav_menu, R.id.nav_order, R.id.nav_contact -> {
                    selectTab(item.itemId)
                    true
                }
                else -> false
            }
        }
        selectTab(R.id.nav_menu)
        binding.bottomNav.selectedItemId = R.id.nav_menu
    }

    private fun selectTab(tabId: Int) {
        currentTab = tabId
        binding.sectionMenu.root.isVisible = tabId == R.id.nav_menu
        binding.sectionOrder.root.isVisible = tabId == R.id.nav_order
        binding.sectionContact.root.isVisible = tabId == R.id.nav_contact
    }

    private fun setupBackHandling() {
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (currentTab != R.id.nav_menu) {
                    binding.bottomNav.selectedItemId = R.id.nav_menu
                    selectTab(R.id.nav_menu)
                } else {
                    // Default behaviour: leave the app.
                    isEnabled = false
                    onBackPressedDispatcher.onBackPressed()
                }
            }
        })
    }

    // ---------------------------------------------------------------- order state

    private fun restoreOrder() {
        val savedDishName = prefs.getString(KEY_DISH, null)
        dish = Order.DISHES.firstOrNull { it.name == savedDishName } ?: Order.DEFAULT_DISH
        qty = prefs.getInt(KEY_QTY, Order.MIN_QTY).coerceIn(Order.MIN_QTY, Order.MAX_QTY)

        extras.clear()
        val savedExtras: Set<String> = prefs.getStringSet(KEY_EXTRAS, emptySet()) ?: emptySet()
        for (name in Order.EXTRAS) {
            if (savedExtras.contains(name)) extras.add(name)
        }
    }

    private fun applyOrderToViews() {
        val chipId = dishChips.firstOrNull { it.second == dish }?.first ?: dishChips[0].first
        binding.sectionOrder.chipsDish.check(chipId)
        for ((id, name) in extraChips) {
            binding.root.findViewById<Chip>(id).isChecked = extras.contains(name)
        }
    }

    private fun saveOrder() {
        prefs.edit()
            .putString(KEY_DISH, dish.name)
            .putInt(KEY_QTY, qty)
            .putStringSet(KEY_EXTRAS, HashSet(extras))
            .apply()
    }

    private fun setupOrderControls() {
        val order = binding.sectionOrder

        order.chipsDish.setOnCheckedStateChangeListener { _, checkedIds ->
            val id = checkedIds.firstOrNull() ?: return@setOnCheckedStateChangeListener
            val selected = dishChips.firstOrNull { it.first == id }?.second
                ?: return@setOnCheckedStateChangeListener
            if (selected != dish) {
                dish = selected
                render()
            }
        }

        order.chipsExtras.setOnCheckedStateChangeListener { _, checkedIds ->
            extras.clear()
            for ((id, name) in extraChips) {
                if (checkedIds.contains(id)) extras.add(name)
            }
            render()
        }

        order.btnQtyMinus.setOnClickListener { changeQty(-1) }
        order.btnQtyPlus.setOnClickListener { changeQty(+1) }

        order.btnCopyOrder.setOnClickListener { copyOrder() }
        order.btnOpenMessenger.setOnClickListener { openMessenger() }
        order.btnOpenSms.setOnClickListener { openSms() }
        order.btnShareOrder.setOnClickListener { shareOrder() }
    }

    private fun changeQty(delta: Int) {
        qty = (qty + delta).coerceIn(Order.MIN_QTY, Order.MAX_QTY)
        render()
    }

    private fun render() {
        val order = binding.sectionOrder
        val extraList = extras.toList()
        order.txtQty.text = qty.toString()
        order.txtSummaryLines.text = Order.summaryLines(dish, qty, extraList)
        order.txtSummaryTotal.text = Order.summaryTotal(dish, qty, extraList)
        saveOrder()
    }

    private fun currentOrderText(): String = Order.orderText(dish, qty, extras.toList())

    // ---------------------------------------------------------------- order actions

    private fun copyOrder() {
        val clipboard = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        clipboard.setPrimaryClip(ClipData.newPlainText("Bojji's Kimchi order", currentOrderText()))
        Toast.makeText(this, R.string.copied_to_clipboard, Toast.LENGTH_SHORT).show()
    }

    private fun openMessenger() {
        val url = "https://m.me/bojikimchi?text=" + Uri.encode(currentOrderText())
        launchExternal(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
    }

    private fun openSms() {
        val uri = Uri.parse("sms:09614724006?body=" + Uri.encode(currentOrderText()))
        launchExternal(Intent(Intent.ACTION_VIEW, uri))
    }

    private fun shareOrder() {
        val send = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_SUBJECT, "Bojji's Kimchi order")
            putExtra(Intent.EXTRA_TEXT, currentOrderText())
        }
        launchExternal(Intent.createChooser(send, getString(R.string.share_order_title)))
    }

    // ---------------------------------------------------------------- contact links

    private fun setupContactLinks() {
        val contact = binding.sectionContact
        contact.linkFacebook.setOnClickListener { openLink("https://www.facebook.com/bojikimchi/") }
        contact.linkMessenger.setOnClickListener { openLink("https://m.me/bojikimchi") }
        contact.linkSms.setOnClickListener { openLink("sms:09614724006") }
    }

    private fun openLink(uri: String) {
        launchExternal(Intent(Intent.ACTION_VIEW, Uri.parse(uri)))
    }

    private fun launchExternal(intent: Intent) {
        try {
            startActivity(intent)
        } catch (e: ActivityNotFoundException) {
            Toast.makeText(this, R.string.no_app_found, Toast.LENGTH_SHORT).show()
        }
    }

    companion object {
        private const val PREFS_NAME = "bojjis_order"
        private const val KEY_DISH = "dish"
        private const val KEY_EXTRAS = "extras"
        private const val KEY_QTY = "qty"
    }
}

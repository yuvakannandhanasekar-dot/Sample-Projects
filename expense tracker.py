"""A small Kivy-based daily expense tracker for mobile devices."""

import json
from datetime import date, timedelta
from pathlib import Path

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput


CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Health", "Other"]


class ExpenseTracker(App):
	def build(self):
		self.title = "Daily Expenses"
		self.selected_day = date.today()
		self.data_path = Path(self.user_data_dir) / "expenses.json"
		self.expenses = self.load_expenses()

		root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
		root.add_widget(Label(text="Daily Expense Tracker", font_size="24sp", size_hint_y=None, height=dp(42)))

		day_bar = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
		self.add_button(day_bar, "‹", lambda *_: self.change_day(-1), width=dp(48))
		self.day_label = Label(font_size="18sp")
		day_bar.add_widget(self.day_label)
		self.add_button(day_bar, "Today", lambda *_: self.set_day(date.today()), width=dp(72))
		self.add_button(day_bar, "›", lambda *_: self.change_day(1), width=dp(48))
		root.add_widget(day_bar)

		self.total_label = Label(font_size="22sp", size_hint_y=None, height=dp(42))
		root.add_widget(self.total_label)

		form = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(150), spacing=dp(7))
		fields = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(7))
		self.amount_input = TextInput(hint_text="Amount", input_filter="float", multiline=False,
									  input_type="number", size_hint_x=0.42)
		self.category_input = Spinner(text=CATEGORIES[0], values=CATEGORIES, size_hint_x=0.58)
		fields.add_widget(self.amount_input)
		fields.add_widget(self.category_input)
		form.add_widget(fields)
		self.note_input = TextInput(hint_text="Note (optional)", multiline=False, size_hint_y=None, height=dp(42))
		form.add_widget(self.note_input)
		self.add_button(form, "Add expense", self.add_expense, height=dp(46))
		root.add_widget(form)

		self.list_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
		self.list_box.bind(minimum_height=self.list_box.setter("height"))
		scroll = ScrollView(do_scroll_x=False)
		scroll.add_widget(self.list_box)
		root.add_widget(scroll)
		self.refresh()
		return root

	@staticmethod
	def add_button(parent, text, callback, width=None, height=None):
		button = Button(text=text, size_hint=(None, None) if width or height else (1, 1))
		if width:
			button.width = width
		if height:
			button.height = height
		button.bind(on_release=callback)
		parent.add_widget(button)
		return button

	def load_expenses(self):
		try:
			return json.loads(self.data_path.read_text(encoding="utf-8"))
		except (OSError, json.JSONDecodeError):
			return {}

	def save_expenses(self):
		self.data_path.parent.mkdir(parents=True, exist_ok=True)
		self.data_path.write_text(json.dumps(self.expenses, indent=2), encoding="utf-8")

	def change_day(self, offset):
		self.set_day(self.selected_day + timedelta(days=offset))

	def set_day(self, selected_day):
		self.selected_day = selected_day
		self.refresh()

	def add_expense(self, *_):
		try:
			amount = round(float(self.amount_input.text), 2)
			if amount <= 0:
				raise ValueError
		except ValueError:
			self.show_message("Enter an amount greater than zero.")
			return

		key = self.selected_day.isoformat()
		self.expenses.setdefault(key, []).append({
			"amount": amount,
			"category": self.category_input.text,
			"note": self.note_input.text.strip(),
		})
		self.save_expenses()
		self.amount_input.text = ""
		self.note_input.text = ""
		self.refresh()

	def remove_expense(self, index):
		key = self.selected_day.isoformat()
		self.expenses[key].pop(index)
		if not self.expenses[key]:
			del self.expenses[key]
		self.save_expenses()
		self.refresh()

	def refresh(self):
		key = self.selected_day.isoformat()
		entries = self.expenses.get(key, [])
		self.day_label.text = self.selected_day.strftime("%A, %b %d, %Y")
		total = sum(item["amount"] for item in entries)
		self.total_label.text = f"Daily total: ${total:,.2f}"
		self.list_box.clear_widgets()
		if not entries:
			self.list_box.add_widget(Label(text="No expenses for this day.", size_hint_y=None, height=dp(48)))
		for index, item in enumerate(entries):
			row = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(8))
			details = item["category"]
			if item.get("note"):
				details += f" · {item['note']}"
			row.add_widget(Label(text=f"{details}\n${item['amount']:,.2f}", halign="left"))
			self.add_button(row, "×", lambda _, i=index: self.remove_expense(i), width=dp(48))
			self.list_box.add_widget(row)

	def show_message(self, message):
		content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
		content.add_widget(Label(text=message))
		close = Button(text="OK", size_hint_y=None, height=dp(44))
		popup = Popup(title="Daily Expenses", content=content, size_hint=(0.85, 0.3))
		close.bind(on_release=popup.dismiss)
		content.add_widget(close)
		popup.open()


if __name__ == "__main__":
	ExpenseTracker().run()

frappe.ready(function () {
	const flight = new URLSearchParams(window.location.search).get("flight");
	if (flight) {
		frappe.web_form.set_value("flight", flight);
		frappe.web_form.set_value("flight_price", 5000);
	}
});

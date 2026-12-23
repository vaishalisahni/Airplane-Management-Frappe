frappe.ready(function () {
	// the "Book Flight" button opens /book-flight-ticket/new?flight=...
	const flight = new URLSearchParams(window.location.search).get("flight");
	if (flight) {
		frappe.web_form.set_value("flight", flight);
		// read-only placeholder; the server replaces it with the price saved on the flight
		frappe.web_form.set_value("flight_price", 5000);
	}
});

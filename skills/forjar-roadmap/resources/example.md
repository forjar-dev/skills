# Example: a bet framed, cut and ordered in waves

A worked example of steps 1 to 5 of `forjar-roadmap` on a neutral online shop in `live`.

```
Bet           Restock alerts
Scope budget  In: ask for an alert, one email when the product is back, remember the request.
              Out: SMS, push, product variants, alert preferences.
Hypothesis    We believe that letting shoppers ask for an alert on out-of-stock products
              will recover lost sales. We will know when 15% of the alert emails end in
              an order, measured over the first 200 emails sent.
Decision      Under 5%: remove it. Between 5% and 15%: one round on the email, then decide.
Riskiest      Shoppers will not leave their email. Tested first with a fake door:
              the button alone, counting clicks until 100 shoppers have seen it.

Wave 0  A  A shopper asks for an alert on an out-of-stock product and gets one email
           when it is back. Contract: `POST /restock-alerts` and the
           `acme.catalog.restock_alert.requested` event. Behind the flag `restock_alerts`.
           Signal: requests and emails sent by product; orders attributed to the link.
Wave 1  B  The product page remembers that the shopper already asked.        Blocked by A
        C  A shopper gets a single email when stock flaps.                   Blocked by A
Later   SMS · product variants · alert preferences
```

B and C run in parallel: one lives in the product page, the other in notifications, and both build against the contract that A fixed. Request and email are one scope because they are one flow a shopper completes: splitting them would leave a request nobody can see working.

In `pre-users` the flag disappears: A ships directly, and the fake door is the only test of demand.

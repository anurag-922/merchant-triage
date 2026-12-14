# Merchant Triage Labeling Guide (v0.3)

Apply these rules to every email, in order. Label only what the email states or what these rules let you derive. Never guess.

## Output fields

Every email gets exactly these 7 fields. No other names, no aliases.

| Field | Type | Missing value |
|---|---|---|
| `category` | one of the 7 allowed values | never missing |
| `urgency` | `P1`, `P2` or `P3` | never missing |
| `merchant_id` | string | `null` |
| `amount` | number (rupees) | `null` |
| `date_from` | string `YYYY-MM-DD` | `null` |
| `date_to` | string `YYYY-MM-DD` | `null` |
| `summary` | string | never missing |

`null` is the only way to say "not stated". Never use `""`, `"N/A"`, `0` or `"unknown"`.

Example:

```json
{
  "category": "settlement_delay",
  "urgency": "P2",
  "merchant_id": "482910",
  "amount": 45000,
  "date_from": null,
  "date_to": null,
  "summary": "Settlement for previous day not credited to merchant account."
}
```

## Category

Pick exactly one value. Never invent a new one.

| Value | Use when | Example phrase |
|---|---|---|
| `settlement_delay` | Money the payment company owes the **merchant** has not arrived, arrived late, or arrived short. | "Yesterday's settlement not credited", "got less than expected" |
| `payment_failure` | A **customer's** payment failed, was declined, is pending/stuck, or was charged twice, with no dispute raised. | "Customer's UPI payment failed but money got debited" |
| `refund` | The merchant wants to send money back to a customer, or asks about a refund they started, with no bank or card-network dispute. | "Please process refund for order 1182" |
| `chargeback` | A bank, issuer or card network has raised a dispute or reversal, or the merchant mentions a chargeback notice or dispute deadline. | "Got a chargeback notice, need to respond" |
| `settlement_report` | The merchant asks for settlement data or a settlement report. | "Send settlement statement for November" |
| `transaction_report` | The merchant asks for transaction data or a transaction report. | "Need all transactions for last week" |
| `other` | Anything else: card machine/terminal problems, onboarding/KYC, account changes, vague emails, spam. | "Call me ASAP", "POS machine not turning on" |

**Key distinctions**
- `settlement_delay` vs `payment_failure`: who is missing money? The merchant means `settlement_delay`. The customer means `payment_failure`.
- `settlement_delay` vs `settlement_report`: is money missing, or is the merchant asking for data? Missing money means `settlement_delay`, even if they also ask for a statement.
- `payment_failure` vs `refund`: a double charge or wrong charge is a `payment_failure`, even when the merchant asks to "refund" the extra charge. The root problem is a processing error. Use `refund` only when the merchant returns money for a business reason (returned order, cancelled service, goodwill).
- Category is never decided by urgency or by whether an amount is present.

## Urgency

Judge by **business impact**, not tone. Capital letters, "URGENT", "ASAP" or exclamation marks never raise urgency on their own.

**P1** if any of these is true:
- Suspected fraud, unauthorized transactions, or account/security compromise
- A chargeback or dispute response deadline within 3 calendar days of the received date
- The merchant cannot accept any payments right now
- A settlement delay where the merchant states a concrete business impact (e.g. cannot pay staff, suppliers or rent)
- A regulatory or compliance deadline (e.g. tax filing) within 3 calendar days of the received date

**P2** if no P1 condition applies and:
- Money is missing or stuck (settlement delay, failed payment, pending refund), or
- A chargeback has no deadline within 3 days, or
- The merchant is blocked from something they need to do

**P3** for everything else: routine requests, report requests with no near deadline, questions, feedback, vague emails, spam.

If several conditions apply, use the highest level.

**Urgency clarifications**
- **Threatened escalation:** a customer or merchant *threatening* to go to the bank, file a chargeback, or complain does not raise urgency, and does not make it a `chargeback`. Label it by its normal rules until a dispute is actually raised.
- **Deadlines more than 3 days away:** a stated deadline more than 3 calendar days after the received date does not raise urgency. A report request with such a deadline is `P3`.

## merchant_id

- Record an ID only when the email labels it as one: "MID", "merchant ID", "merchant code", "merchant no.".
- Store it as a **string**, exactly as written but without the label and spaces: `"MID 0482910"` becomes `"0482910"` (keep leading zeros). Use uppercase letters for alphanumeric IDs.
- An unlabeled number (order number, phone number, transaction ID) is **not** a merchant ID.
- If there are several merchant IDs, record the one tied to the primary issue. If you can't tell which, use `null`.

## amount

A plain number in rupees, or `null`.

- Remove `Rs`, `INR`, `₹`, commas and words: `"Rs 45,000"` → `45000`, `"₹1,250.50"` → `1250.5`
- Expand Indian and short forms: `k` = ×1,000, `L`/`lakh` = ×1,00,000, `cr`/`crore` = ×1,00,00,000. `"4.5k"` → `4500`, `"1.5 lakh"` → `150000`
- Approximate amounts count: `"about 500"` → `500`
- Ranges: use the **larger** value. `"between 2,000 and 3,000"` → `3000`
- Record the amount as stated. Never add, multiply or subtract amounts yourself.
- Several unrelated amounts: record the one tied to the primary issue. If you can't tell which, use `null`.
- Another currency (USD, AED, ...): `null`. Never convert.

## date_from and date_to

- Fill these **only** for `settlement_report` and `transaction_report`. For all other categories, both are `null`.
- Format: `YYYY-MM-DD` only.
- Relative dates are worked out from the email's `received_date`:
  - "yesterday" → both fields = received date minus 1 day
  - "last week" → Monday to Sunday of the previous calendar week
  - "last month" → first to last day of the previous calendar month
  - "since 1 Dec" → `date_from` = that date, `date_to` = received date
- A single day: `date_from` and `date_to` are the same date.
- A report request with no period at all: both `null`.

## summary

- English only, even when the email is in Hindi or Hinglish
- 15 words maximum, one sentence
- Facts from the email only. No advice, no guesses.
- No customer names, phone numbers, card numbers or UPI IDs. The merchant ID and amount may appear.

## Language

Label Hindi, Hinglish and English emails by their meaning, using the same rules. Example: "settlement nahi aaya" is a `settlement_delay`.

## Tie-break rules

1. **Refund vs chargeback:** any bank, issuer, card network or formal dispute makes it a `chargeback`, even if the merchant says "refund" or "money back". Use `refund` only when no dispute exists.
2. **Two or more issues in one email:** the primary issue is the one with the **highest urgency**. If urgency is equal, use this order: `chargeback` > `settlement_delay` > `payment_failure` > `settlement_report` > `transaction_report` > `refund` > `other`. `category`, `urgency`, `amount` and dates all describe the primary issue. Mention the second issue in `summary` only if it fits within 15 words.
3. **One label per email.** Never split an email into several labels.
4. **Gap in this guide:** if no rule decides a case, stop. Add a rule here first, then label. Record the email ID in the changelog.

## Data file note

Relative dates need a reference date, so `data/emails.csv` needs a `received_date` column (`YYYY-MM-DD`):

`id, received_date, subject, body`

## Changelog

- **v0.3:** After testing on sample emails A, B and C: added rules for double charge vs refund, threatened escalation, and deadlines more than 3 days away. Accepted the v0.2 open decisions as written (terminal/KYC issues go to `other`; `settlement_delay` is its own category, second in tie-break order; "near deadline" means within 3 calendar days; ranges use the larger value).
- **v0.2:** Split missing-money cases into `settlement_delay` (merchant) and `payment_failure` (customer). Renamed the data-request categories to `settlement_report` and `transaction_report`. Replaced `range` with `date_from`/`date_to`. Used `null` for all missing values. Added rules for `merchant_id` format, lakh/k amounts, relative dates, summary and tone. Made the P1 conditions concrete. Fixed the circular tie-break rule.
- **v0.1:** First draft.
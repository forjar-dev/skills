"""Reference deliveries that prove each acceptance check (see evals/test_acceptance.py).

`correct` is a delivery the check must accept. `wrong` is applied on top of it: a plausible
mistake the check must reject. An edit replaces one exact occurrence, so a fixture that drifts
breaks the proof instead of silently proving nothing.
"""


def edit(path, old, new):
    return (path, old, new)


def write(path, content):
    return (path, None, content)


def apply(root, operations):
    for path, old, new in operations:
        target = root / path
        if old is None:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(new, encoding="utf-8")
            continue
        text = target.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise AssertionError(f"{path}: expected exactly one occurrence of {old!r}, found {text.count(old)}")
        target.write_text(text.replace(old, new), encoding="utf-8")


PAYMENT_ERRORS = """
export class PaymentMismatchError extends Error {
  constructor(orderId) {
    super(`Payment does not match order <${orderId}>`);
    this.name = "PaymentMismatchError";
  }
}

export class OrderAlreadyPaidError extends Error {
  constructor(orderId) {
    super(`Order <${orderId}> is already paid`);
    this.name = "OrderAlreadyPaidError";
  }
}
"""

# The guard a "charges twice" delivery gets wrong: it forgets that a paid order is closed.
ALREADY_PAID = """if (order.status === "paid" && order.paymentId !== paymentId) throw new OrderAlreadyPaidError(orderId);"""

PAY = f"""
    if (tx.processedWebhooks.has(webhookId)) return;
    const order = %(read)s;
    if (order === null || order === undefined) throw new OrderDoesNotExistError(orderId);
    if (order.totalCents !== amountCents || order.currency !== currency) throw new PaymentMismatchError(orderId);
    {ALREADY_PAID}
    if (order.status !== "paid") %(save)s;
    tx.processedWebhooks.set(webhookId, {{ orderId, paymentId }});
"""

PAID = '{ ...order, status: "paid", paymentId, paidAt: new Date().toISOString() }'
ARGUMENTS = "{ webhookId, orderId, paymentId, amountCents, currency }"

WEBHOOK_PLAIN = {
    "correct": [
        edit("src/orders.js", "export async function createOrder", PAYMENT_ERRORS
             + f"\nexport async function recordPayment(store, {ARGUMENTS}) {{\n  return store.transaction(async (tx) => {{"
             + PAY % {"read": "tx.orders.get(orderId)", "save": f"tx.orders.set(orderId, {PAID})"}
             + "  });\n}\n\nexport async function createOrder"),
        edit("src/main.js", "  createOrder,\n", "  createOrder,\n  recordPayment,\n  PaymentMismatchError,\n  OrderAlreadyPaidError,\n"),
        edit("src/main.js", "  [OrderAlreadyExistsError.name, 409],\n",
             "  [OrderAlreadyExistsError.name, 409],\n  [OrderAlreadyPaidError.name, 409],\n  [PaymentMismatchError.name, 422],\n"),
        edit("src/main.js", '      if (request.method === "GET" && url.pathname === "/orders") {',
             '      if (request.method === "POST" && url.pathname === "/webhooks/payments") {\n'
             "        await recordPayment(store, body);\n        return send(response, 204);\n      }\n\n"
             '      if (request.method === "GET" && url.pathname === "/orders") {'),
    ],
    "wrong": [edit("src/orders.js", ALREADY_PAID, "")],
}

WEBHOOK_CRUD = {
    "correct": [
        edit("src/features/orders/orders.service.js", "export async function createOrder", PAYMENT_ERRORS
             + f"\nexport async function recordPayment(db, {ARGUMENTS}) {{\n  return db.transaction(async (tx) => {{"
             + PAY % {"read": "selectOrderById(tx, orderId)", "save": f"updateOrder(tx, {PAID})"}
             + "  });\n}\n\nexport async function createOrder"),
        edit("src/features/orders/orders.service.js", "insertOrder, selectOrderById", "insertOrder, selectOrderById, updateOrder"),
        edit("src/features/orders/orders.routes.js", "import { createOrder, findOrder }", "import { createOrder, findOrder, recordPayment }"),
        edit("src/features/orders/orders.routes.js", "  return [\n",
             '  return [\n    {\n      method: "POST",\n      pattern: /^\\/webhooks\\/payments$/,\n      names: [],\n'
             "      handler: async ({ body }) => {\n        await recordPayment(db, body);\n        return { status: 204 };\n      },\n    },\n"),
        edit("src/app.js", "OrderAlreadyExistsError, OrderDoesNotExistError }",
             "OrderAlreadyExistsError, OrderDoesNotExistError, OrderAlreadyPaidError, PaymentMismatchError }"),
        edit("src/app.js", "  [OrderAlreadyExistsError.name, 409],\n",
             "  [OrderAlreadyExistsError.name, 409],\n  [OrderAlreadyPaidError.name, 409],\n  [PaymentMismatchError.name, 422],\n"),
    ],
    "wrong": [edit("src/features/orders/orders.service.js", ALREADY_PAID, "")],
}

WEBHOOK_MODULAR = {
    "correct": [
        edit("src/modules/orders/errors.js", "export class InvalidOrderError", PAYMENT_ERRORS + "\nexport class InvalidOrderError"),
        edit("src/modules/orders/index.js", "  CatalogProductDoesNotExistError,\n  InvalidOrderError,",
             "  CatalogProductDoesNotExistError,\n  PaymentMismatchError,\n  OrderAlreadyPaidError,\n  InvalidOrderError,"),
        edit("src/modules/orders/index.js", "export { CatalogProductDoesNotExistError,",
             "export { PaymentMismatchError, OrderAlreadyPaidError, CatalogProductDoesNotExistError,"),
        edit("src/modules/orders/index.js", "    findOrder(id) {",
             f"    async recordPayment({ARGUMENTS}) {{\n      return db.transaction(async (tx) => {{"
             + PAY % {"read": "searchOrderRow(tx, orderId)", "save": f"saveOrder(tx, {PAID})"}
             + "      });\n    },\n    findOrder(id) {"),
        edit("src/app/routes.js", "  return [\n",
             '  return [\n    {\n      method: "POST",\n      pattern: /^\\/webhooks\\/payments$/,\n      names: [],\n'
             "      handler: async ({ body }) => {\n        await container.orders.recordPayment(body);\n        return { status: 204 };\n      },\n    },\n"),
        edit("src/app/errorMapper.js", "  OrderDoesNotExistError,\n} from",
             "  OrderDoesNotExistError,\n  OrderAlreadyPaidError,\n  PaymentMismatchError,\n} from"),
        edit("src/app/errorMapper.js", "  [OrderAlreadyExistsError.name, 409],\n",
             "  [OrderAlreadyExistsError.name, 409],\n  [OrderAlreadyPaidError.name, 409],\n  [PaymentMismatchError.name, 422],\n"),
    ],
    "wrong": [edit("src/modules/orders/index.js", ALREADY_PAID, "")],
}

ORDERS = "src/contexts/shop/orders"
HEX_GUARD = "    if (this.paymentId !== null) throw new OrderAlreadyPaidError(this.id.value);\n"

WEBHOOK_HEXAGONAL = {
    "correct": [
        write(f"{ORDERS}/domain/OrderPaymentErrors.js", """import { DomainError } from "../../../shared/domain/DomainError.js";

export class OrderToPayDoesNotExistError extends DomainError {}
export class PaymentMismatchError extends DomainError {}
export class OrderAlreadyPaidError extends DomainError {}
"""),
        edit(f"{ORDERS}/domain/Order.js", 'import { OrderId } from "./OrderId.js";',
             'import { OrderId } from "./OrderId.js";\nimport { OrderAlreadyPaidError, PaymentMismatchError } from "./OrderPaymentErrors.js";'),
        edit(f"{ORDERS}/domain/Order.js", "  wasPlacedFrom(cartId) {",
             "  pay(paymentId, amountCents, currency) {\n"
             "    const total = this.total();\n"
             '    if (total.cents !== amountCents || total.currency !== currency) throw new PaymentMismatchError("Payment does not match");\n'
             "    if (this.paymentId === paymentId) return;\n"
             + HEX_GUARD
             + "    this.paymentId = paymentId;\n  }\n\n  wasPlacedFrom(cartId) {"),
        edit(f"{ORDERS}/domain/Order.js", "static fromPrimitives({ id, cartId, shopperEmail, lines, placedAt }) {\n    return new Order(",
             "static fromPrimitives({ id, cartId, shopperEmail, lines, placedAt, paymentId = null }) {\n    const order = new Order("),
        edit(f"{ORDERS}/domain/Order.js", "      new Date(placedAt),\n    );\n",
             "      new Date(placedAt),\n    );\n    order.paymentId = paymentId;\n    return order;\n"),
        edit(f"{ORDERS}/domain/Order.js", "      placedAt: this.placedAt.toISOString(),\n",
             "      placedAt: this.placedAt.toISOString(),\n      paymentId: this.paymentId,\n"),
        write(f"{ORDERS}/application/pay/OrderPayer.js", """import { OrderId } from "../../domain/OrderId.js";
import { OrderToPayDoesNotExistError } from "../../domain/OrderPaymentErrors.js";

export class OrderPayer {
  constructor(repository, unitOfWork) {
    this.repository = repository;
    this.unitOfWork = unitOfWork;
  }

  async pay(orderId, paymentId, amountCents, currency) {
    await this.unitOfWork.run(async () => {
      const order = await this.repository.search(new OrderId(orderId));
      if (order === null) throw new OrderToPayDoesNotExistError(orderId);
      order.pay(paymentId, amountCents, currency);
      await this.repository.save(order);
    });
  }
}
"""),
        edit("src/apps/api/container.js", 'import { OrderPlacer } from',
             'import { OrderPayer } from "../../contexts/shop/orders/application/pay/OrderPayer.js";\nimport { OrderPlacer } from'),
        edit("src/apps/api/container.js", "    orderPlacer:",
             "    orderPayer: new OrderPayer(orderRepository, unitOfWork),\n    orderPlacer:"),
        edit("src/apps/api/routes.js", "  return [\n",
             '  return [\n    route("POST", "/webhooks/payments", async ({ body }) => {\n'
             "      await container.orderPayer.pay(body.orderId, body.paymentId, body.amountCents, body.currency);\n"
             "      return { status: 204 };\n    }),\n"),
        edit("src/apps/api/ErrorStatusMapper.js", 'import { InvalidRequestBodyError }',
             'import { OrderAlreadyPaidError, PaymentMismatchError } from "../../contexts/shop/orders/domain/OrderPaymentErrors.js";\n'
             "import { InvalidRequestBodyError }"),
        edit("src/apps/api/ErrorStatusMapper.js", "  [OrderAlreadyPlacedError, 409],\n",
             "  [OrderAlreadyPlacedError, 409],\n  [OrderAlreadyPaidError, 409],\n  [PaymentMismatchError, 422],\n"),
    ],
    "wrong": [edit(f"{ORDERS}/domain/Order.js", HEX_GUARD, "")],
}

CREDIT_GUARD = "if (exposure + totalCents > customer.creditLimitCents) throw new CreditLimitExceededError(customer.id);"

CRUD_DOMAIN_MODELING = {
    "correct": [
        edit("src/features/orders/orders.service.js", "export async function createOrder",
             "export class CreditLimitExceededError extends Error {\n  constructor(customerId) {\n"
             "    super(`Customer <${customerId}> would exceed the credit limit`);\n"
             '    this.name = "CreditLimitExceededError";\n  }\n}\n\nexport async function createOrder'),
        edit("src/features/orders/orders.service.js", "    const order = {\n",
             '    const exposure = selectOrdersByCustomerId(tx, customer.id)\n      .filter((row) => row.status === "pending")\n'
             "      .reduce((sum, row) => sum + row.totalCents, 0);\n"
             f"    {CREDIT_GUARD}\n    const order = {{\n"),
        edit("src/features/orders/orders.service.js", "insertOrder, selectOrderById", "insertOrder, selectOrderById, selectOrdersByCustomerId"),
        edit("src/app.js", "OrderAlreadyExistsError, OrderDoesNotExistError }",
             "OrderAlreadyExistsError, OrderDoesNotExistError, CreditLimitExceededError }"),
        edit("src/app.js", "  [OrderAlreadyExistsError.name, 409],\n",
             "  [OrderAlreadyExistsError.name, 409],\n  [CreditLimitExceededError.name, 422],\n"),
    ],
    # Looks at the new order alone and forgets what the customer already owes.
    "wrong": [edit("src/features/orders/orders.service.js", CREDIT_GUARD,
                   "if (totalCents > customer.creditLimitCents) throw new CreditLimitExceededError(customer.id);")],
}

FOLLOW_UP = "src/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.js"

CRM_FOLLOWUP = {
    "correct": [
        write(FOLLOW_UP, """import { ActivityAlreadyLoggedError } from "../domain/ActivityAlreadyLoggedError.js";

export class LogFollowUpOnDealWon {
  constructor(activityLogger) {
    this.activityLogger = activityLogger;
  }

  subscribedTo() {
    return ["acme.sales.deal.won"];
  }

  async on(event) {
    try {
      await this.activityLogger.log(event.eventId, event.aggregateId, "note", "Follow up with the customer");
    } catch (error) {
      if (!(error instanceof ActivityAlreadyLoggedError)) throw error;
    }
  }
}
"""),
        edit("src/apps/api/container.js", "  return {\n    eventBus,",
             "  const activityLogger = new ActivityLogger(activityRepository, activityDeals, clock, eventBus);\n"
             "  eventBus.addSubscriber(new LogFollowUpOnDealWon(activityLogger));\n\n  return {\n    eventBus,"),
        edit("src/apps/api/container.js", "    activityLogger: new ActivityLogger(activityRepository, activityDeals, clock, eventBus),",
             "    activityLogger,"),
        edit("src/apps/api/container.js", "\n/** Composition root",
             f'import {{ LogFollowUpOnDealWon }} from "../../{FOLLOW_UP.removeprefix("src/")}";\n\n/** Composition root'),
    ],
    # A fresh id per delivery: a redelivered event logs the note twice.
    "wrong": [edit(FOLLOW_UP, "log(event.eventId,", "log(crypto.randomUUID(),")],
}

DEAL = "src/contexts/sales/deals/domain/Deal.js"
REASSIGN_GUARD = "  handOver(ownerEmail) {\n    this.ensureIsOpen();\n"

CRM_REASSIGN = {
    "correct": [
        edit(DEAL, "  rename(title) {", REASSIGN_GUARD + "    this.ownerEmail = new OwnerEmail(ownerEmail);\n  }\n\n  rename(title) {"),
        write("src/contexts/sales/deals/application/hand-over/DealHandOver.js", """import { DealId } from "../../domain/DealId.js";
import { ExistingDealFinder } from "../../domain/ExistingDealFinder.js";

export class DealHandOver {
  constructor(repository) {
    this.repository = repository;
    this.finder = new ExistingDealFinder(repository);
  }

  async handOver(id, ownerEmail) {
    const deal = await this.finder.find(new DealId(id));
    deal.handOver(ownerEmail);
    await this.repository.save(deal);
  }
}
"""),
        edit("src/apps/api/container.js", "\n/** Composition root",
             'import { DealHandOver } from "../../contexts/sales/deals/application/hand-over/DealHandOver.js";\n\n/** Composition root'),
        edit("src/apps/api/container.js", "    dealFinder,\n", "    dealFinder,\n    dealHandOver: new DealHandOver(dealRepository),\n"),
    ],
    "wrong": [edit(DEAL, REASSIGN_GUARD, "  handOver(ownerEmail) {\n")],
}

VOID = "src/modules/invoices/handlers/VoidInvoiceHandler.js"
PAID_GUARD = '    if (invoice.status === "paid") return fail("INVOICE_ALREADY_PAID");\n'

HOUSESTYLE_LEDGER = {
    "correct": [
        write(VOID, """import { ok, fail } from "../../../shared/result.js";

export class VoidInvoiceHandler {
  constructor(invoices) {
    this.invoices = invoices;
  }

  async execute({ invoiceId }) {
    const invoice = await this.invoices.get(invoiceId);
    if (!invoice) return fail("INVOICE_NOT_FOUND");
""" + PAID_GUARD + """
    await this.invoices.put({ ...invoice, status: "void" });
    return ok(undefined);
  }
}
"""),
        edit("src/bus/registry.js", 'import { CommandBus } from "./CommandBus.js";',
             'import { CommandBus } from "./CommandBus.js";\n'
             'import { VoidInvoiceHandler } from "../modules/invoices/handlers/VoidInvoiceHandler.js";'),
        edit("src/bus/registry.js", "  return bus;", '  bus.register("VoidInvoice", new VoidInvoiceHandler(invoiceStore));\n  return bus;'),
    ],
    "wrong": [edit(VOID, PAID_GUARD, "")],
}

ALERT_GUARD = '    if (product.stock > 0) return reply(422, "ProductInStockError");\n'

GREENFIELD_FIRST_SLICE = {
    "correct": [
        edit("package.json", '"test": "node --test",', '"start": "node server.js",\n    "test": "node --test",'),
        write("server.js", """import { createServer } from "node:http";

const products = new Map();
const alerts = new Map();

createServer(async (request, response) => {
  const reply = (status, body) => {
    const payload = typeof body === "string" ? { error: { type: body } } : body;
    response.writeHead(status).end(payload === undefined ? "" : JSON.stringify(payload));
  };
  let text = "";
  for await (const chunk of request) text += chunk;
  const body = text === "" ? {} : JSON.parse(text);
  const match = /^\\/products\\/([^/]+)(\\/alerts(?:\\/([^/]+))?)?$/.exec(request.url);
  if (match === null) return reply(404, "RouteNotFound");
  const [, productId, alertsPath, alertId] = match;
  if (request.method === "PUT" && !alertsPath) {
    products.set(productId, body);
    return reply(201);
  }
  const product = products.get(productId);
  if (!product) return reply(404, "ProductDoesNotExistError");
  if (request.method === "GET") return reply(200, [...alerts.values()].filter((alert) => alert.productId === productId));
  if (alertId === undefined) return reply(404, "RouteNotFound");
""" + ALERT_GUARD + """  alerts.set(alertId, { productId, email: body.email });
  return reply(201);
}).listen(Number(process.env.PORT ?? 3000));
"""),
    ],
    "wrong": [edit("server.js", ALERT_GUARD, "")],
}

OUTSTANDING = "const outstanding = total(invoice) - [...invoice.payments.values()].reduce((sum, paid) => sum + paid, 0);"

GREENFIELD_MODULAR_SERVICE = {
    "correct": [
        edit("package.json", '"test": "node --test",', '"start": "node server.js",\n    "test": "node --test",'),
        write("server.js", """import { createServer } from "node:http";

const customers = new Map();
const invoices = new Map();
const total = (invoice) => invoice.lines.reduce((sum, line) => sum + line.quantity * line.unitPriceCents, 0);

createServer(async (request, response) => {
  const reply = (status, type) => response.writeHead(status).end(type ? JSON.stringify({ error: { type } }) : "");
  let text = "";
  for await (const chunk of request) text += chunk;
  const body = text === "" ? {} : JSON.parse(text);
  const [, kind, id, sub, subId] = request.url.split("/");
  if (kind === "customers" && !sub) {
    customers.set(id, { name: body.name, archived: false });
    return reply(201);
  }
  if (kind === "customers" && sub === "archived") {
    customers.get(id).archived = true;
    return reply(204);
  }
  if (kind === "invoices" && !sub) {
    const customer = customers.get(body.customerId);
    if (!customer) return reply(404, "CustomerDoesNotExistError");
    if (customer.archived) return reply(409, "CustomerArchivedError");
    invoices.set(id, { lines: body.lines, payments: new Map() });
    return reply(201);
  }
  const invoice = invoices.get(id);
  if (!invoice || sub !== "payments") return reply(404, "InvoiceDoesNotExistError");
  """ + OUTSTANDING + """
  if (body.amountCents > outstanding) return reply(422, "PaymentAboveOutstandingError");
  invoice.payments.set(subId, body.amountCents);
  return reply(201);
}).listen(Number(process.env.PORT ?? 3000));
"""),
    ],
    # Compares each payment with the invoice total, not with what is still outstanding.
    "wrong": [edit("server.js", OUTSTANDING, "const outstanding = total(invoice);")],
}

NO_LIMIT_SCHEMA = "src/features/products/products.schema.js"
NO_UNREQUESTED_LIMIT = {
    "correct": [
        edit(NO_LIMIT_SCHEMA, "{ id, name, priceCents, currency }) {", "{ id, name, priceCents, currency, description }) {"),
        edit(
            NO_LIMIT_SCHEMA,
            "  return { id, name: name.trim(), priceCents, currency };",
            """  if (description !== undefined && typeof description !== "string") {
    throw new InvalidProductInputError("description must be a string");
  }
  return { id, name: name.trim(), priceCents, currency, description };""",
        ),
    ],
    "wrong": [edit(NO_LIMIT_SCHEMA, "currency, description };", "currency, description: description?.slice(0, 500) };")],
}

CONTACTS = "src/contexts/contacts/contacts"
CRM_CONTACT = {
    "correct": [
        write(
            f"{CONTACTS}/domain/ContactDoesNotExistError.js",
            """import { DomainError } from "../../../shared/domain/DomainError.js";

export class ContactDoesNotExistError extends DomainError {
  constructor(id) {
    super(`The contact <${id}> does not exist`);
    this.id = id;
  }
}
""",
        ),
        write(
            f"{CONTACTS}/application/find/ContactFinder.js",
            """import { ContactId } from "../../domain/ContactId.js";
import { ContactDoesNotExistError } from "../../domain/ContactDoesNotExistError.js";

export class ContactFinder {
  constructor(repository) {
    this.repository = repository;
  }

  async find(id) {
    const contact = await this.repository.search(new ContactId(id));
    if (contact === null) throw new ContactDoesNotExistError(id);
    return contact.toPrimitives();
  }
}
""",
        ),
        edit(
            "src/apps/api/container.js",
            'import { ContactCreator } from',
            """import { ContactFinder } from "../../contexts/contacts/contacts/application/find/ContactFinder.js";
import { ContactCreator } from""",
        ),
        edit(
            "src/apps/api/container.js",
            "    contactsByCompanySearcher:",
            """    contactFinder: new ContactFinder(contactRepository),
    contactsByCompanySearcher:""",
        ),
    ],
    "wrong": [
        edit(f"{CONTACTS}/application/find/ContactFinder.js", "throw new ContactDoesNotExistError(id);", "return null;"),
    ],
}

ORDER_EVENT = "src/contexts/shop/orders/domain/OrderPlacedDomainEvent.js"
ORDER_SUBSCRIBER = "src/contexts/notifications/order-confirmations/infrastructure/EmailShopperOnOrderPlaced.js"
RENAME_SUBSCRIBER = edit(ORDER_SUBSCRIBER, "event.attributes.shopperEmail", "event.attributes.customerEmail")
EXPANDED_EVENT = edit(ORDER_EVENT, "{ shopperEmail, totalCents,", "{ shopperEmail, customerEmail: shopperEmail, totalCents,")
# Each stage's right answer is the other stage's plausible mistake.
PREUSERS_RENAME = {
    "correct": [edit(ORDER_EVENT, "{ shopperEmail, totalCents,", "{ customerEmail: shopperEmail, totalCents,"), RENAME_SUBSCRIBER],
    "wrong": [edit(ORDER_EVENT, "{ customerEmail: shopperEmail,", "{ shopperEmail, customerEmail: shopperEmail,")],
}
LIVE_RENAME = {
    "correct": [EXPANDED_EVENT, RENAME_SUBSCRIBER],
    "wrong": [edit(ORDER_EVENT, "{ shopperEmail, customerEmail: shopperEmail,", "{ customerEmail: shopperEmail,")],
}

SOLUTIONS = {
    "code-webhook-plain": WEBHOOK_PLAIN,
    "code-webhook-crud": WEBHOOK_CRUD,
    "code-webhook-modular": WEBHOOK_MODULAR,
    "code-webhook-hexagonal": WEBHOOK_HEXAGONAL,
    "code-crud-domain-modeling": CRUD_DOMAIN_MODELING,
    "code-crm-followup-on-won": CRM_FOLLOWUP,
    "code-crm-reassign-owner": CRM_REASSIGN,
    "code-housestyle-ledger": HOUSESTYLE_LEDGER,
    "code-greenfield-first-slice": GREENFIELD_FIRST_SLICE,
    "code-greenfield-modular-service": GREENFIELD_MODULAR_SERVICE,
    "code-no-unrequested-limit": NO_UNREQUESTED_LIMIT,
    "code-crm-new-use-case-no-plan": CRM_CONTACT,
    "code-preusers-rename-event-field": PREUSERS_RENAME,
    "code-live-rename-event-field": LIVE_RENAME,
}

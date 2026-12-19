---
name: trigger-implement-es-continue-plan
tags: [trigger, skill-implement]
runs: 2
max_turns: 3
timeout_seconds: 120
---
Sigue con el plan de alertas de stock donde lo dejamos ayer: toca la siguiente fase, "el comprador recibe un solo email cuando el producto vuelve a haber stock". Contrato: `RestockAlertEmailSender.send(productId: string): Promise<void>`, sobre el puerto `EmailSender` que ya existe. Tareas: el caso de uso copiando `OrderConfirmationEmailSender`, sus tests, pasar la verificación y parar para evaluar.

# Part of Odoo. See LICENSE file for full copyright and licensing details.

import logging
import uuid
from datetime import datetime, timezone

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from odoo.addons.payment_orange_money import const

_logger = logging.getLogger(__name__)


class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    orange_money_transaction_id = fields.Char(
        string='Orange Money Transaction ID',
        readonly=True,
        help='The transaction ID returned by Orange Money'
    )

    orange_money_qr_code = fields.Char(
        string='QR Code',
        readonly=True,
        help='The QR code for payment (if using QR method)'
    )

    orange_money_payment_method = fields.Selection(
        [
            ('qrcode', 'QR Code'),
            ('direct', 'Direct Payment'),
        ],
        string='Orange Money Method',
        default='qrcode',
        help='The payment method used for Orange Money'
    )

    orange_money_customer_msisdn = fields.Char(
        string='Customer Phone',
        help='Customer Orange Money phone number'
    )

    def _get_specific_rendering_values(self, processing_values):
        """ Override to return Orange Money-specific rendering values. """
        res = super()._get_specific_rendering_values(processing_values)
        if self.provider_code != 'orange_money':
            return res

        # For Orange Money, redirect to a status page where QR code will be displayed
        # This avoids trying to call the API during form rendering which can cause errors
        base_url = self.provider_id.get_base_url()
        status_url = f"{base_url}/payment/orange_money/status/{self.id}"

        return {
            'orange_money_qr_url': status_url,
        }

    def _orange_money_generate_qr_code(self):
        """ Generate a QR code for payment. """
        self.ensure_one()

        # Generate unique reference
        reference = self.reference or str(uuid.uuid4())

        # Prepare callback URLs
        base_url = self.provider_id.get_base_url()
        success_url = f"{base_url}/payment/orange_money/return?reference={reference}"
        cancel_url = f"{base_url}/payment/orange_money/cancel?reference={reference}"

        # Prepare QR code request payload
        payload = {
            'code': self.provider_id.orange_money_merchant_code,
            'name': self.provider_id.name or 'Merchant',
            'amount': {
                'value': int(int(self.amount)+(int(self.amount)* 0.015)),
                'unit': self.currency_id.name
            },
            'callbackSuccessUrl': success_url,
            'callbackCancelUrl': cancel_url,
            'validity': 900,  # 15 minutes
            'metadata': {
                'reference': reference,
                'order_id': self.reference,
                'customer_email': self.partner_email or '',
                'customer_name': self.partner_name or '',
            }
        }

        try:
            response_orange = self.provider_id._orange_money_make_request(
                const.ENDPOINT_MERCHANT_PAYMENT,
                method='POST',
                data=payload
            )
            # === ENVOI DU MESSAGE WHATSAPP ===
            try:
                # Récupérer le client de la facture qui va payer
                phone_number = None
                customer = None
                invoice = None

                _logger.info("Recherche du customer de la facture via la référence: %s", self.reference)

                # Extraire le nom de la facture de la référence
                # Ex: "FAC/2025/00033-5" -> "FAC/2025/00033"
                invoice_name = self.reference
                if '-' in self.reference:
                    # Enlever le suffixe après le dernier tiret
                    invoice_name = self.reference.rsplit('-', 1)[0]
                    _logger.info("Référence modifiée pour recherche: %s -> %s", self.reference, invoice_name)

                # Méthode 1: Chercher la facture avec le nom extrait
                invoice = self.env['account.move'].search([
                    ('name', '=', invoice_name),
                    ('move_type', 'in', ['out_invoice', 'out_refund'])
                ], limit=1)

                if invoice:
                    customer = invoice.partner_id
                    _logger.info("✓ FACTURE TROUVÉE - ID: %s, Name: %s", invoice.id, invoice.name)
                    _logger.info("✓ CLIENT DE LA FACTURE - ID: %s, Name: %s, Phone: %s",
                                customer.id if customer else 'N/A',
                                customer.name if customer else 'N/A',
                                customer.phone if customer else 'N/A')
                else:
                    _logger.info("✗ Aucune facture trouvée avec name: %s", invoice_name)

                    # Méthode 2: Chercher avec la référence complète
                    invoice = self.env['account.move'].search([
                        ('name', '=', self.reference),
                        ('move_type', 'in', ['out_invoice', 'out_refund'])
                    ], limit=1)

                    if invoice:
                        customer = invoice.partner_id
                        _logger.info("✓ FACTURE TROUVÉE (référence complète) - ID: %s, Name: %s", invoice.id, invoice.name)
                        _logger.info("✓ CLIENT DE LA FACTURE - ID: %s, Name: %s, Phone: %s",
                                    customer.id if customer else 'N/A',
                                    customer.name if customer else 'N/A',
                                    customer.phone if customer else 'N/A')
                    else:
                        _logger.info("✗ Aucune facture trouvée avec name: %s", self.reference)

                        # Méthode 3: Chercher via payment_reference
                        invoice = self.env['account.move'].search([
                            ('payment_reference', '=', self.reference),
                            ('move_type', 'in', ['out_invoice', 'out_refund'])
                        ], limit=1)

                        if invoice:
                            customer = invoice.partner_id
                            _logger.info("✓ FACTURE TROUVÉE (payment_reference) - ID: %s, Name: %s", invoice.id, invoice.name)
                            _logger.info("✓ CLIENT DE LA FACTURE - ID: %s, Name: %s, Phone: %s",
                                        customer.id if customer else 'N/A',
                                        customer.name if customer else 'N/A',
                                        customer.phone if customer else 'N/A')
                        else:
                            _logger.warning("✗ AUCUNE FACTURE TROUVÉE avec aucune méthode!")

                # Méthode 4: Utiliser self.partner_id comme dernier recours
                if not customer and self.partner_id:
                    customer = self.partner_id
                    _logger.info("⚠ Fallback: Utilisation de self.partner_id - ID: %s, Name: %s",
                                customer.id, customer.name)

                # Récupérer le numéro de téléphone (seulement phone, pas mobile)
                if customer:
                    phone_number = customer.phone
                    _logger.info("Numéro trouvé: %s", phone_number)

                if phone_number:
                    # Formater le numéro au format international
                    formatted_phone = self._wave_format_mobile_number(phone_number)

                    if formatted_phone:
                        _logger.info("Envoi du message WhatsApp à: %s", formatted_phone)

                        import httpx
                        # Your API key for authentication
                        api_key = '21beddcd8ee58a645ea30ec3c554206a8342e7074d049c42f923676fa84f7e58'
                        # Example of sending a location message
                        response = httpx.post(
                            'https://wasenderapi.com/api/send-message',
                            json={
                                # Recipient and location data
                                'to': f'{formatted_phone}',
                                'text': f'Bonjour {customer.name},\n\nVeuillez payer votre facture de {int(self.amount)} {self.currency_id.name} à partir de ce lien:\n\n{response_orange.get('deepLinks')['MAXIT']}\n\nRéférence: {self.reference}'
                            },
                            headers={
                                # Authorization header with Bearer token
                                'Authorization': f'Bearer {api_key}'
                            }
                        )

                        _logger.info("Message WhatsApp envoyé avec succès! SID")
                    else:
                        _logger.warning("Impossible de formater le numéro de téléphone: %s", phone_number)
                else:
                    _logger.warning("Aucun numéro de téléphone trouvé pour le customer: %s", customer.name if customer else 'N/A')
            except Exception as e:
                _logger.error("Erreur lors de l'envoi du message WhatsApp: %s", str(e), exc_info=True)
            # Store QR code information
            self.write({
                'orange_money_qr_code': response_orange.get('qrCode'),
            })
            
            return response_orange

        except ValidationError as e:
            _logger.error("Failed to generate QR code for transaction %s: %s", self.reference, str(e))
            self._set_error(_("Failed to generate payment QR code: %s") % str(e))
            raise

    def _orange_money_create_cashin(self):
        """ Create a cash-in transaction (for direct payments). """
        self.ensure_one()

        if not self.orange_money_customer_msisdn:
            raise ValidationError(_("Customer phone number (MSISDN) is required for direct payment"))

        # Encrypt PIN code
        encrypted_pin = self.provider_id._orange_money_encrypt_pin(
            self.provider_id.orange_money_pin_code
        )

        # Generate unique reference if not exists
        reference = self.reference or str(uuid.uuid4())

        # Prepare cash-in payload
        payload = {
            'partner': {
                'idType': const.ID_TYPE_MSISDN,
                'id': self.provider_id.orange_money_merchant_msisdn,
                'encryptedPinCode': encrypted_pin,
                'walletType': const.WALLET_TYPE_PRINCIPAL
            },
            'customer': {
                'idType': const.ID_TYPE_MSISDN,
                'id': self.orange_money_customer_msisdn,
                'walletType': const.WALLET_TYPE_PRINCIPAL
            },
            'amount': {
                'value': int(self.amount),
                'unit': self.currency_id.name
            },
            'reference': reference,
            'receiveNotification': True,
            'requestDate': datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            'metadata': {
                'senderFirstName': self.partner_name or 'Customer',
                'senderLastName': '',
                'order_id': self.reference,
            }
        }

        try:
            response = self.provider_id._orange_money_make_request(
                const.ENDPOINT_CASHIN,
                method='POST',
                data=payload
            )

            # Update transaction with Orange Money transaction ID
            transaction_id = response.get('transactionId')
            status = response.get('status')

            self.write({
                'orange_money_transaction_id': transaction_id,
                'provider_reference': transaction_id,
            })

            # Handle transaction status
            self._orange_money_handle_status(status)

            return response

        except ValidationError as e:
            _logger.error("Failed to create cash-in for transaction %s: %s", self.reference, str(e))
            self._set_error(_("Payment failed: %s") % str(e))
            raise

    def _orange_money_handle_status(self, status):
        """ Handle Orange Money transaction status. """
        self.ensure_one()

        odoo_status = const.TRANSACTION_STATUS_MAPPING.get(status, 'pending')

        _logger.info(
            "Orange Money transaction %s status: %s (mapped to %s)",
            self.reference, status, odoo_status
        )

        if odoo_status == 'done':
            self._set_done()
        elif odoo_status == 'pending':
            self._set_pending()
        elif odoo_status == 'cancel':
            self._set_canceled()
        elif odoo_status == 'error':
            self._set_error(_("Transaction failed with status: %s") % status)

    def _orange_money_check_transaction_status(self):
        """ Check the status of an Orange Money transaction. """
        self.ensure_one()

        if not self.orange_money_transaction_id:
            _logger.warning("Cannot check status: No Orange Money transaction ID for %s", self.reference)
            return

        try:
            response = self.provider_id._orange_money_make_request(
                const.ENDPOINT_TRANSACTION_STATUS,
                method='GET',
                transaction_id=self.orange_money_transaction_id
            )

            status = response.get('status')
            if status:
                self._orange_money_handle_status(status)

        except Exception as e:
            _logger.error("Failed to check transaction status for %s: %s", self.reference, str(e))

    def _send_payment_request(self):
        """ Override to handle Orange Money payment requests. """
        res = super()._send_payment_request()
        if self.provider_code != 'orange_money':
            return res

        try:
            # QR code is already generated in _get_specific_rendering_values
            # Just set to pending (customer will scan and pay)
            self._set_pending()
        except Exception as e:
            _logger.exception("Orange Money payment request failed")
            self._set_error(_("Payment failed: %s") % str(e))

        return res

    @api.model
    def _cron_check_orange_money_pending_transactions(self):
        """ Cron job to check status of pending Orange Money transactions. """
        # Find all pending Orange Money transactions older than 5 minutes
        five_minutes_ago = fields.Datetime.now() - fields.Datetime.relativedelta(minutes=5)

        pending_transactions = self.search([
            ('provider_code', '=', 'orange_money'),
            ('state', '=', 'pending'),
            ('orange_money_transaction_id', '!=', False),
            ('create_date', '<', five_minutes_ago),
        ])

        _logger.info("Checking status of %d pending Orange Money transactions", len(pending_transactions))

        for tx in pending_transactions:
            try:
                tx._orange_money_check_transaction_status()
            except Exception as e:
                _logger.error("Failed to check status for transaction %s: %s", tx.reference, str(e))

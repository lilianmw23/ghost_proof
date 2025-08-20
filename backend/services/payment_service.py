import os
from typing import Dict, Optional
from datetime import datetime

class PaymentService:
    def __init__(self):
        self.stripe = None
        self.initialized = False
        
        print("PaymentService.__init__() called")
        print(f"Current working directory: {os.getcwd()}")
        print(f"Environment variables available: {list(os.environ.keys())}")
        
        try:
            import stripe
            print("Stripe module imported successfully")
            
            # Debug: Check if .env file is loaded
            stripe_api_key = os.getenv("STRIPE_SECRET_KEY")
            print(f"Stripe API key loaded: {stripe_api_key[:20] if stripe_api_key else 'None'}...")
            
            if not stripe_api_key:
                print("Stripe API key not configured")
                return
            
            # Set the API key
            stripe.api_key = stripe_api_key
            print("Stripe API key set successfully")
            
            # Set the stripe client directly - do this BEFORE the test
            self.stripe = stripe
            self.initialized = True
            print("Stripe Payment service initialized successfully")
            
            # Test the Stripe client (optional - for debugging only)
            try:
                print("Attempting Stripe API test...")
                # Use a different API call that doesn't trigger the 'Secret' bug
                # Instead of stripe.Customer.list(), use stripe.Account.retrieve()
                test_response = stripe.Account.retrieve()
                print(f"Stripe API test successful: {test_response}")
            except stripe.error.AuthenticationError as auth_error:
                print(f"Stripe authentication error: {auth_error}")
                # Don't return - keep the service initialized
            except stripe.error.APIConnectionError as conn_error:
                print(f"Stripe connection error: {conn_error}")
                # Don't return - keep the service initialized
            except stripe.error.RateLimitError as rate_error:
                print(f"Stripe rate limit error: {rate_error}")
                # Don't return - keep the service initialized
            except stripe.error.InvalidRequestError as req_error:
                print(f"Stripe invalid request error: {req_error}")
                # Don't return - keep the service initialized
            except stripe.error.APIError as api_error:
                print(f"Stripe API error: {api_error}")
                # Don't return - keep the service initialized
            except Exception as test_error:
                print(f"Stripe API test failed with unexpected error: {test_error}")
                print(f"Test error type: {type(test_error).__name__}")
                import traceback
                traceback.print_exc()
                # Don't return - keep the service initialized
                print("Continuing with PaymentService initialization despite test failure")
            
            print("PaymentService initialization completed successfully")
                
        except ImportError as e:
            print(f"Stripe not available: {e}")
            self.stripe = None
            self.initialized = False
        except Exception as e:
            print(f"Stripe initialization failed: {e}")
            print(f"Error type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            self.stripe = None
            self.initialized = False
    
    async def create_payment_intent(self, amount: int, currency: str = "usd", metadata: Dict = None) -> Dict:
        """
        Create a payment intent for one-time payments
        """
        if not self.initialized:
            return {"error": "Stripe not configured"}
        
        try:
            intent = self.stripe.PaymentIntent.create(
                amount=amount,
                currency=currency,
                metadata=metadata or {}
            )
            return {
                "success": True,
                "client_secret": intent.client_secret,
                "payment_intent_id": intent.id
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def create_subscription(self, customer_id: str, price_id: str) -> Dict:
        """
        Create a subscription for recurring payments
        """
        if not self.initialized:
            return {"error": "Stripe not configured"}
        
        try:
            subscription = self.stripe.Subscription.create(
                customer=customer_id,
                items=[{"price": price_id}],
                payment_behavior="default_incomplete",
                expand=["latest_invoice.payment_intent"]
            )
            return {
                "success": True,
                "subscription_id": subscription.id,
                "client_secret": subscription.latest_invoice.payment_intent.client_secret
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def create_customer(self, email: str, name: str = None) -> Dict:
        """
        Create a Stripe customer
        """
        if not self.initialized:
            return {"error": "Stripe not configured"}
        
        try:
            customer = self.stripe.Customer.create(
                email=email,
                name=name
            )
            return {
                "success": True,
                "customer_id": customer.id
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def get_payment_intent(self, payment_intent_id: str) -> Dict:
        """
        Retrieve payment intent status
        """
        if not self.initialized:
            return {"error": "Stripe not configured"}
        
        try:
            intent = self.stripe.PaymentIntent.retrieve(payment_intent_id)
            return {
                "success": True,
                "status": intent.status,
                "amount": intent.amount,
                "currency": intent.currency
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def create_checkout_session(self, price_id: str, success_url: str, cancel_url: str) -> Dict:
        """
        Create a checkout session for subscriptions
        """
        if not self.initialized:
            return {"error": "Stripe not configured"}
        
        try:
            session = self.stripe.checkout.Session.create(
                payment_method_types=["card"],
                line_items=[{"price": price_id, "quantity": 1}],
                mode="subscription",
                success_url=success_url,
                cancel_url=cancel_url
            )
            return {
                "success": True,
                "session_id": session.id,
                "url": session.url
            }
        except Exception as e:
            return {"error": str(e)} 
    
    async def create_checkout_session_enhanced(self, session_data: Dict) -> Dict:
        """
        Create an enhanced checkout session for subscriptions with metadata
        """
        if not self.initialized:
            return {"error": "Stripe not configured"}
        
        try:
            # Extract session data
            price_id = session_data.get("price_id")
            success_url = session_data.get("success_url")
            cancel_url = session_data.get("cancel_url")
            customer_email = session_data.get("customer_email")
            metadata = session_data.get("metadata", {})
            
            # Create or get customer
            customer = None
            if customer_email:
                try:
                    # Try to find existing customer
                    customers = self.stripe.Customer.list(email=customer_email, limit=1)
                    if customers.data:
                        customer = customers.data[0]
                    else:
                        # Create new customer
                        customer = self.stripe.Customer.create(
                            email=customer_email,
                            metadata=metadata
                        )
                except Exception as e:
                    print(f"Customer creation/retrieval failed: {e}")
            
            # Create checkout session
            try:
                session_data = {
                    "mode": "subscription",
                    "line_items": [{"price": price_id, "quantity": 1}],
                    "success_url": success_url,
                    "cancel_url": cancel_url,
                    "metadata": metadata
                }
                
                # Add customer email if provided
                if customer_email:
                    session_data["customer_email"] = customer_email
                
                print(f"Creating Stripe checkout session with data: {session_data}")
                session = self.stripe.checkout.Session.create(**session_data)
                
                return {
                    "success": True,
                    "session_id": session.id,
                    "url": session.url
                }
                
            except Exception as e:
                print(f"Error creating checkout session: {e}")
                return {
                    "success": False,
                    "error": str(e)
                }
        except Exception as e:
            return {"error": str(e)} 
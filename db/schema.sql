CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA IF NOT EXISTS shop;
CREATE SCHEMA IF NOT EXISTS kb;
CREATE SCHEMA IF NOT EXISTS ops;

CREATE TABLE IF NOT EXISTS shop.customers (
  customer_id text PRIMARY KEY, customer_unique_id text NOT NULL,
  customer_zip_code_prefix text, customer_city text, customer_state char(2));
CREATE TABLE IF NOT EXISTS shop.geolocation (
  zip_code_prefix text PRIMARY KEY, lat double precision, lng double precision, city text, state char(2));
CREATE TABLE IF NOT EXISTS shop.sellers (
  seller_id text PRIMARY KEY, seller_zip_code_prefix text, seller_city text, seller_state char(2));
CREATE TABLE IF NOT EXISTS shop.category_translation (
  product_category_name text PRIMARY KEY, product_category_name_english text NOT NULL);
CREATE TABLE IF NOT EXISTS shop.products (
  product_id text PRIMARY KEY, product_category_name text, product_name_length int,
  product_description_length int, product_photos_qty int, product_weight_g int,
  product_length_cm int, product_height_cm int, product_width_cm int);
CREATE TABLE IF NOT EXISTS shop.orders (
  order_id text PRIMARY KEY, customer_id text NOT NULL REFERENCES shop.customers,
  order_status text NOT NULL, order_purchase_timestamp timestamp NOT NULL, order_approved_at timestamp,
  order_delivered_carrier_date timestamp, order_delivered_customer_date timestamp,
  order_estimated_delivery_date timestamp);
CREATE TABLE IF NOT EXISTS shop.order_items (
  order_id text REFERENCES shop.orders, order_item_id int, product_id text REFERENCES shop.products,
  seller_id text REFERENCES shop.sellers, shipping_limit_date timestamp,
  price numeric(10,2) NOT NULL, freight_value numeric(10,2) NOT NULL, PRIMARY KEY (order_id, order_item_id));
CREATE TABLE IF NOT EXISTS shop.order_payments (
  order_id text REFERENCES shop.orders, payment_sequential int, payment_type text,
  payment_installments int, payment_value numeric(10,2) NOT NULL, PRIMARY KEY (order_id, payment_sequential));
CREATE TABLE IF NOT EXISTS shop.order_reviews (
  review_id text, order_id text REFERENCES shop.orders, review_score int NOT NULL,
  review_comment_title text, review_comment_message text, review_creation_date timestamp,
  review_answer_timestamp timestamp, PRIMARY KEY (review_id, order_id));

CREATE INDEX IF NOT EXISTS orders_purchase_idx ON shop.orders (order_purchase_timestamp);
CREATE INDEX IF NOT EXISTS orders_customer_idx ON shop.orders (customer_id);
CREATE INDEX IF NOT EXISTS customers_unique_idx ON shop.customers (customer_unique_id);
CREATE INDEX IF NOT EXISTS items_product_idx ON shop.order_items (product_id);
CREATE INDEX IF NOT EXISTS items_seller_idx ON shop.order_items (seller_id);
CREATE INDEX IF NOT EXISTS reviews_order_idx ON shop.order_reviews (order_id);

CREATE TABLE IF NOT EXISTS kb.docs (
  id text PRIMARY KEY, kind text NOT NULL, title text NOT NULL, body text NOT NULL,
  embedding vector(384) NOT NULL,
  tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', title || ' ' || body)) STORED);
CREATE INDEX IF NOT EXISTS docs_tsv_idx ON kb.docs USING gin (tsv);
CREATE TABLE IF NOT EXISTS ops.traces (
  id bigserial PRIMARY KEY, created_at timestamptz DEFAULT now(), variant text, question text,
  status text, sql text, attempts int, latency_ms int, prompt_tokens int, completion_tokens int,
  cost_usd numeric(12,7), steps jsonb);

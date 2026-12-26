# Reference answers to check by hand

## simple-01 (dev)
**How many orders have the status shipped?**

```sql
SELECT COUNT(*) FROM orders WHERE order_status = 'shipped'
```
1 row(s): 1107

- [ ] checked

## simple-02 (test)
**How many sellers are registered in the state of SP?**

```sql
SELECT COUNT(*) FROM sellers WHERE seller_state = 'SP'
```
1 row(s): 1849

- [ ] checked

## simple-03 (test)
**What is the highest single item price ever sold, counting all orders?**

```sql
SELECT MAX(price) FROM order_items
```
1 row(s): 6735.00

- [ ] checked

## simple-04 (dev)
**How many orders are there for each order status?**

```sql
SELECT order_status, COUNT(*) FROM orders GROUP BY 1
```
8 row(s): shipped | 1107; unavailable | 609; invoiced | 314; created | 5; approved | 2; processing | 301; delivered | 96478; canceled | 625

- [ ] checked

## simple-05 (test)
**How many products are in the catalogue?**

```sql
SELECT COUNT(*) FROM products
```
1 row(s): 32951

- [ ] checked

## simple-06 (test)
**How many products have no category?**

```sql
SELECT COUNT(*) FROM products WHERE product_category_name IS NULL
```
1 row(s): 610

- [ ] checked

## simple-07 (dev)
**What is the average review score across all reviews?**

```sql
SELECT AVG(review_score) FROM order_reviews
```
1 row(s): 4.0864206240425703

- [ ] checked

## simple-08 (test)
**How many reviews were given for each score from 1 to 5?**

```sql
SELECT review_score, COUNT(*) FROM order_reviews GROUP BY 1
```
5 row(s): 1 | 11424; 3 | 8179; 5 | 57328; 2 | 3151; 4 | 19142

- [ ] checked

## simple-09 (test)
**How many reviews include a written comment message?**

```sql
SELECT COUNT(*) FROM order_reviews WHERE review_comment_message IS NOT NULL
```
1 row(s): 40977

- [ ] checked

## simple-10 (dev)
**Which 5 cities have the most sellers, and how many sellers does each have?**

```sql
SELECT seller_city, COUNT(*) FROM sellers GROUP BY 1 ORDER BY 2 DESC LIMIT 5
```
5 row(s): sao paulo | 694; curitiba | 127; rio de janeiro | 96; belo horizonte | 68; ribeirao preto | 52

- [ ] checked

## simple-11 (test)
**What is the heaviest product weight in grams?**

```sql
SELECT MAX(product_weight_g) FROM products
```
1 row(s): 40425

- [ ] checked

## simple-12 (test)
**How many payment records used boleto?**

```sql
SELECT COUNT(*) FROM order_payments WHERE payment_type = 'boleto'
```
1 row(s): 19784

- [ ] checked

## simple-13 (dev)
**What is the largest number of installments used in any payment?**

```sql
SELECT MAX(payment_installments) FROM order_payments
```
1 row(s): 24

- [ ] checked

## simple-14 (test)
**What is the total payment value for each payment type, over all orders?**

```sql
SELECT payment_type, SUM(payment_value) FROM order_payments GROUP BY 1
```
5 row(s): not_defined | 0.00; boleto | 2869361.27; debit_card | 217989.79; voucher | 379436.87; credit_card | 12542084.19

- [ ] checked

## simple-15 (test)
**What was the date and time of the first order ever placed?**

```sql
SELECT MIN(order_purchase_timestamp) FROM orders
```
1 row(s): 2016-09-04 21:15:19

- [ ] checked

## simple-16 (dev)
**How many different product categories are there, using the original category names?**

```sql
SELECT COUNT(DISTINCT product_category_name) FROM products
```
1 row(s): 73

- [ ] checked

## simple-17 (test)
**What is the average number of photos per product, ignoring products with no photo information?**

```sql
SELECT AVG(product_photos_qty) FROM products
```
1 row(s): 2.1889861166939798

- [ ] checked

## simple-18 (test)
**How many customer states are there in the data?**

```sql
SELECT COUNT(DISTINCT customer_state) FROM customers
```
1 row(s): 27

- [ ] checked

## simple-19 (dev)
**List the 3 seller states with the most sellers.**

```sql
SELECT seller_state, COUNT(*) FROM sellers GROUP BY 1 ORDER BY 2 DESC LIMIT 3
```
3 row(s): SP | 1849; PR | 349; MG | 244

- [ ] checked

## simple-20 (test)
**What is the median review score?**

```sql
SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY review_score) FROM order_reviews
```
1 row(s): 5.0

- [ ] checked

## simple-21 (test)
**What percentage of reviews are bad reviews?**

```sql
SELECT 100.0 * AVG((review_score <= 2)::int) FROM order_reviews
```
1 row(s): 14.688986535515601064000

- [ ] checked

## simple-22 (dev)
**What is the average number of installments for credit card payments?**

```sql
SELECT AVG(payment_installments) FROM order_payments WHERE payment_type = 'credit_card'
```
1 row(s): 3.5071554137639169

- [ ] checked

## simple-23 (test)
**What is the largest freight charged on a single item, counting all orders?**

```sql
SELECT MAX(freight_value) FROM order_items
```
1 row(s): 409.68

- [ ] checked

## simple-24 (test)
**How many products weigh more than 10 kilograms?**

```sql
SELECT COUNT(*) FROM products WHERE product_weight_g > 10000
```
1 row(s): 1891

- [ ] checked

## simple-25 (dev)
**How many orders were paid with more than one payment record?**

```sql
SELECT COUNT(*) FROM (SELECT order_id FROM order_payments GROUP BY 1 HAVING COUNT(*) > 1) x
```
1 row(s): 2961

- [ ] checked

## join-01 (dev)
**What are the top 10 product categories by revenue? Show the English name and the revenue.**

```sql
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown'), SUM(i.price) FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 10
```
10 row(s): health_beauty | 1255695.13; watches_gifts | 1198185.21; bed_bath_table | 1035964.06; sports_leisure | 979740.92; computers_accessories | 904322.02; furniture_decor | 727465.05; housewares | 626825.80; cool_stuff | 620770.49; auto | 586585.73; garden_tools | 481009.94

- [ ] checked

## join-02 (test)
**Revenue by customer state, all states.**

```sql
SELECT c.customer_state, SUM(i.price) FROM orders o JOIN order_items i USING (order_id) JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1
```
27 row(s): AC | 15982.95; AL | 80314.81; AM | 22356.84; AP | 13474.30; BA | 507108.83; CE | 226264.06; DF | 300886.45; ES | 273532.13; GO | 287870.46; MA | 119291.62; MG | 1573508.20; MS | 116754.65

- [ ] checked

## join-03 (test)
**Which 5 customer states have the longest average delivery time, and what is it in days?**

```sql
SELECT c.customer_state, AVG(EXTRACT(EPOCH FROM o.order_delivered_customer_date - o.order_purchase_timestamp)/86400) FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL GROUP BY 1 ORDER BY 2 DESC LIMIT 5
```
5 row(s): RR | 29.3875460140018067; AP | 27.1850677169707020; AM | 26.4259909003831418; AL | 24.5438553619740647; PA | 23.7729169113616788

- [ ] checked

## join-04 (dev)
**What is the late delivery rate for each customer state?**

```sql
SELECT c.customer_state, 100.0 * AVG((o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date)::int) FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL GROUP BY 1
```
27 row(s): AC | 3.750000000000000000000; AL | 21.410579345088161209000; AM | 2.758620689655172414000; AP | 2.985074626865671642000; BA | 12.162162162162162162000; CE | 13.760750586395621579000; DF | 5.673076923076923077000; ES | 10.726817042606516291000; GO | 6.540623403168114461000; MA | 17.433751743375174338000; MG | 4.571076272679231989000; MS | 9.700427960057061341000

- [ ] checked

## join-05 (test)
**How many units of health_beauty products were sold?**

```sql
SELECT COUNT(*) FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') AND t.product_category_name_english = 'health_beauty'
```
1 row(s): 9634

- [ ] checked

## join-06 (test)
**What is the revenue from sellers based in RJ?**

```sql
SELECT SUM(i.price) FROM orders o JOIN order_items i USING (order_id) JOIN sellers s USING (seller_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND s.seller_state = 'RJ'
```
1 row(s): 837466.37

- [ ] checked

## join-07 (dev)
**Which seller has the highest revenue? Give the seller id and the revenue.**

```sql
SELECT i.seller_id, SUM(i.price) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 1
```
1 row(s): 4869f7a5dfa277a7dca6462dcf3b52b2 | 229237.63

- [ ] checked

## join-08 (test)
**How many units were shipped by sellers to customers in the same state as the seller?**

```sql
SELECT COUNT(*) FROM orders o JOIN order_items i USING (order_id) JOIN customers c USING (customer_id) JOIN sellers s USING (seller_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND c.customer_state = s.seller_state
```
1 row(s): 40462

- [ ] checked

## join-09 (test)
**What is the GMV for customers in Minas Gerais?**

```sql
SELECT SUM(i.price + i.freight_value) FROM orders o JOIN order_items i USING (order_id) JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND c.customer_state = 'MG'
```
1 row(s): 1843074.43

- [ ] checked

## join-10 (dev)
**What is the average item price in each of the 5 categories with the most units sold? Show English category and average price.**

```sql
SELECT cat, avg_price FROM (SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS cat, AVG(i.price) AS avg_price, COUNT(*) n FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 3 DESC LIMIT 5) x
```
5 row(s): bed_bath_table | 93.3553266648643778; health_beauty | 130.3399553664106290; sports_leisure | 114.0559860302677532; furniture_decor | 87.6675162689804772; computers_accessories | 116.2218249582315898

- [ ] checked

## join-11 (test)
**How many units did customers in Bahia (BA) buy from sellers in SP?**

```sql
SELECT COUNT(*) FROM orders o JOIN order_items i USING (order_id) JOIN customers c USING (customer_id) JOIN sellers s USING (seller_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND c.customer_state = 'BA' AND s.seller_state = 'SP'
```
1 row(s): 2701

- [ ] checked

## join-12 (test)
**Which 5 customer cities have the most orders? Show the city and number of orders.**

```sql
SELECT c.customer_city, COUNT(*) FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 5
```
5 row(s): sao paulo | 15291; rio de janeiro | 6801; belo horizonte | 2737; brasilia | 2112; curitiba | 1502

- [ ] checked

## join-13 (dev)
**What is the average review score of late deliveries compared with on-time deliveries?**

```sql
SELECT (o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date)::int, AVG(r.review_score) FROM orders o JOIN order_reviews r USING (order_id) WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL GROUP BY 1
```
2 row(s): 0 | 4.2899804322689674; 1 | 2.2710251209237010

- [ ] checked

## join-14 (test)
**What is the total freight for the furniture_decor category?**

```sql
SELECT SUM(i.freight_value) FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') AND t.product_category_name_english = 'furniture_decor'
```
1 row(s): 172160.99

- [ ] checked

## join-15 (test)
**What is the freight share for each customer state?**

```sql
SELECT c.customer_state, 100 * SUM(i.freight_value) / SUM(i.price) FROM orders o JOIN order_items i USING (order_id) JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1
```
27 row(s): AC | 23.0667680246762957; AL | 19.8152619672511209; AM | 24.5065492260981427; AP | 20.6949526134938364; BA | 19.6801601739019216; CE | 21.3284204305358969; DF | 16.7640516879374262; ES | 18.1144715979069808; GO | 18.2977822733183530; MA | 26.3189820039328831; MG | 17.1315427526847334; MS | 16.3771121749754721

- [ ] checked

## join-16 (dev)
**How many sellers had more than 100,000 in revenue?**

```sql
SELECT COUNT(*) FROM (SELECT i.seller_id FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 HAVING SUM(i.price) > 100000) x
```
1 row(s): 18

- [ ] checked

## join-17 (test)
**What is the revenue per active seller for each seller state?**

```sql
SELECT s.seller_state, SUM(i.price) / COUNT(DISTINCT i.seller_id) FROM orders o JOIN order_items i USING (order_id) JOIN sellers s USING (seller_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1
```
23 row(s): AC | 267.0000000000000000; AM | 1177.0000000000000000; BA | 15017.503684210526; CE | 1681.3116666666666667; DF | 3236.6826666666666667; ES | 2070.8530434782608696; GO | 1656.2930000000000000; MA | 36408.950000000000; MG | 4174.7698333333333333; MS | 1710.3380000000000000; MT | 4267.6800000000000000; PA | 1238.0000000000000000

- [ ] checked

## join-18 (test)
**Which product (product id) has the most units sold, and how many?**

```sql
SELECT i.product_id, COUNT(*) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 1
```
1 row(s): aca2eb7d00ea1a7b8ebd4e68314663af | 527

- [ ] checked

## join-19 (dev)
**What is the average delivery time in days for orders from customers in SP?**

```sql
SELECT AVG(EXTRACT(EPOCH FROM o.order_delivered_customer_date - o.order_purchase_timestamp)/86400) FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AND c.customer_state = 'SP'
```
1 row(s): 8.76138599608492524736

- [ ] checked

## join-20 (test)
**How many products in the catalogue have never appeared in a valid order?**

```sql
SELECT COUNT(*) FROM products p WHERE NOT EXISTS (SELECT 1 FROM orders o JOIN order_items i USING (order_id) WHERE i.product_id = p.product_id AND o.order_status NOT IN ('canceled','unavailable'))
```
1 row(s): 222

- [ ] checked

## join-21 (test)
**For each seller state, how many active sellers are there?**

```sql
SELECT s.seller_state, COUNT(DISTINCT i.seller_id) FROM orders o JOIN order_items i USING (order_id) JOIN sellers s USING (seller_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1
```
23 row(s): AC | 1; AM | 1; BA | 19; CE | 12; DF | 30; ES | 23; GO | 40; MA | 1; MG | 240; MS | 5; MT | 4; PA | 1

- [ ] checked

## join-22 (dev)
**What share of total revenue comes from customers in SP, as a percentage?**

```sql
SELECT 100 * SUM(i.price) FILTER (WHERE c.customer_state = 'SP') / SUM(i.price) FROM orders o JOIN order_items i USING (order_id) JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 38.2667398092996014

- [ ] checked

## join-23 (test)
**What is the average product weight in grams per unit sold in the toys category?**

```sql
SELECT AVG(p.product_weight_g) FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') AND t.product_category_name_english = 'toys'
```
1 row(s): 1862.6017634092578986

- [ ] checked

## join-24 (test)
**Which 3 categories have the highest total freight? Show English category and freight.**

```sql
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown'), SUM(i.freight_value) FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 3
```
3 row(s): bed_bath_table | 204422.07; health_beauty | 181970.65; furniture_decor | 172160.99

- [ ] checked

## join-25 (dev)
**How many customers live in each state? Only count people with at least one valid order.**

```sql
SELECT c.customer_state, COUNT(DISTINCT c.customer_unique_id) FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1
```
27 row(s): AC | 77; AL | 399; AM | 142; AP | 67; BA | 3244; CE | 1301; DF | 2058; ES | 1950; GO | 1934; MA | 715; MG | 11134; MS | 687

- [ ] checked

## join-26 (test)
**What is the late delivery rate for orders that include at least one item from a seller in SP?**

```sql
SELECT 100.0 * AVG((o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date)::int) FROM orders o WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AND EXISTS (SELECT 1 FROM order_items i JOIN sellers s USING (seller_id) WHERE i.order_id = o.order_id AND s.seller_state = 'SP')
```
1 row(s): 7.308224666715232753000

- [ ] checked

## join-27 (test)
**Average order value by customer state, for the 5 states with the highest average order value.**

```sql
SELECT c.customer_state, SUM(i.price) / COUNT(DISTINCT o.order_id) FROM orders o JOIN order_items i USING (order_id) JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 5
```
5 row(s): PB | 216.3354048964218456; AP | 198.1514705882352941; AC | 197.3203703703703704; AL | 195.4131630170316302; RO | 187.1204878048780488

- [ ] checked

## join-28 (dev)
**How many orders contain items from more than one seller?**

```sql
SELECT COUNT(*) FROM (SELECT o.order_id FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 HAVING COUNT(DISTINCT i.seller_id) > 1) x
```
1 row(s): 1277

- [ ] checked

## join-29 (test)
**What are the 5 categories with the lowest revenue? Show the English name and revenue.**

```sql
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown'), SUM(i.price) FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 LIMIT 5
```
5 row(s): security_and_services | 283.29; fashion_childrens_clothes | 569.85; cds_dvds_musicals | 730.00; home_comfort_2 | 760.27; flowers | 1110.04

- [ ] checked

## join-30 (test)
**How many units were sold in categories that have no English translation, leaving out products with no category at all?**

```sql
SELECT COUNT(*) FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') AND p.product_category_name IS NOT NULL AND t.product_category_name_english IS NULL
```
1 row(s): 22

- [ ] checked

## time-01 (dev)
**What was the revenue in November 2017?**

```sql
SELECT SUM(i.price) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND date_trunc('month', o.order_purchase_timestamp)::date = '2017-11-01'
```
1 row(s): 1003862.14

- [ ] checked

## time-02 (test)
**Show monthly revenue for 2017.**

```sql
SELECT date_trunc('month', o.order_purchase_timestamp)::date, SUM(i.price) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND o.order_purchase_timestamp >= '2017-01-01' AND o.order_purchase_timestamp < '2018-01-01' GROUP BY 1
```
12 row(s): 2017-01-01 | 120098.27; 2017-02-01 | 244959.35; 2017-03-01 | 368341.32; 2017-04-01 | 353842.98; 2017-05-01 | 503159.19; 2017-06-01 | 429916.61; 2017-07-01 | 492287.30; 2017-08-01 | 568245.79; 2017-09-01 | 621415.91; 2017-10-01 | 660179.62; 2017-11-01 | 1003862.14; 2017-12-01 | 742183.79

- [ ] checked

## time-03 (test)
**What was the month-over-month revenue growth in percent for each month from February to December 2017?**

```sql
SELECT m, 100 * (rev - prev) / prev FROM (SELECT m, rev, LAG(rev) OVER (ORDER BY m) prev FROM (SELECT date_trunc('month', o.order_purchase_timestamp)::date m, SUM(i.price) rev FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1) a) b WHERE m BETWEEN '2017-02-01' AND '2017-12-01'
```
11 row(s): 2017-02-01 | 103.9657607057953458; 2017-03-01 | 50.3683447886353389; 2017-04-01 | -3.9361155571685523; 2017-05-01 | 42.1984378494664498; 2017-06-01 | -14.5565422346752725; 2017-07-01 | 14.5076250950155194; 2017-08-01 | 15.4297074086615682; 2017-09-01 | 9.3568876242796273; 2017-10-01 | 6.2379654875588879; 2017-11-01 | 52.0589411711921674; 2017-12-01 | -26.0671599787596333

- [ ] checked

## time-04 (dev)
**Which month in the data had the most orders, and how many?**

```sql
SELECT date_trunc('month', o.order_purchase_timestamp)::date, COUNT(*) FROM orders o WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 1
```
1 row(s): 2017-11-01 | 7423

- [ ] checked

## time-05 (test)
**How much did revenue grow in percent from the first half of 2017 to the first half of 2018?**

```sql
SELECT 100 * (b - a) / a FROM (SELECT SUM(i.price) FILTER (WHERE date_trunc('month', o.order_purchase_timestamp)::date BETWEEN '2017-01-01' AND '2017-06-01') a, SUM(i.price) FILTER (WHERE date_trunc('month', o.order_purchase_timestamp)::date BETWEEN '2018-01-01' AND '2018-06-01') b FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable')) x
```
1 row(s): 177.8836706931422648

- [ ] checked

## time-06 (test)
**How many orders were placed on 24 November 2017?**

```sql
SELECT COUNT(*) FROM orders o WHERE o.order_status NOT IN ('canceled','unavailable') AND o.order_purchase_timestamp::date = '2017-11-24'
```
1 row(s): 1166

- [ ] checked

## time-07 (dev)
**What is the average order value for each quarter of 2017?**

```sql
SELECT EXTRACT(QUARTER FROM o.order_purchase_timestamp), SUM(i.price) / COUNT(DISTINCT o.order_id) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND o.order_purchase_timestamp >= '2017-01-01' AND o.order_purchase_timestamp < '2018-01-01' GROUP BY 1
```
4 row(s): 1 | 143.1860484185864897; 2 | 139.5487725005421817; 3 | 135.1505825632784251; 4 | 136.8261998180370749

- [ ] checked

## time-08 (test)
**What was the late delivery rate for orders purchased in March 2018?**

```sql
SELECT 100.0 * AVG((o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date)::int) FROM orders o WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AND date_trunc('month', o.order_purchase_timestamp)::date = '2018-03-01'
```
1 row(s): 18.963301442239040411000

- [ ] checked

## time-09 (test)
**How many new customers were there in each month of 2018 from January to August?**

```sql
SELECT date_trunc('month', f)::date, COUNT(*) FROM (SELECT c.customer_unique_id, MIN(o.order_purchase_timestamp) f FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1) x WHERE f >= '2018-01-01' AND f < '2018-09-01' GROUP BY 1
```
8 row(s): 2018-01-01 | 6951; 2018-02-01 | 6357; 2018-03-01 | 6931; 2018-04-01 | 6698; 2018-05-01 | 6586; 2018-06-01 | 5920; 2018-07-01 | 6016; 2018-08-01 | 6209

- [ ] checked

## time-10 (dev)
**On which day of the week are the most orders placed, and how many orders is that in total?**

```sql
SELECT TRIM(TO_CHAR(o.order_purchase_timestamp, 'Day')), COUNT(*) FROM orders o WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 1
```
1 row(s): Monday | 15979

- [ ] checked

## time-11 (test)
**At what hour of the day (0 to 23) are the most orders placed?**

```sql
SELECT EXTRACT(HOUR FROM o.order_purchase_timestamp), COUNT(*) FROM orders o WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 1
```
1 row(s): 16 | 6594

- [ ] checked

## time-12 (test)
**What was the average delivery time in days for orders purchased in 2017 and in 2018?**

```sql
SELECT EXTRACT(YEAR FROM o.order_purchase_timestamp), AVG(EXTRACT(EPOCH FROM o.order_delivered_customer_date - o.order_purchase_timestamp)/86400) FROM orders o WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AND (o.order_purchase_timestamp >= '2017-01-01' AND o.order_purchase_timestamp < '2018-01-01' OR o.order_purchase_timestamp >= '2018-01-01' AND o.order_purchase_timestamp < '2019-01-01') GROUP BY 1
```
2 row(s): 2017 | 13.02552668113785733444; 2018 | 12.13769307652954885648

- [ ] checked

## time-13 (dev)
**How many active sellers were there in each month of the second quarter of 2018?**

```sql
SELECT date_trunc('month', o.order_purchase_timestamp)::date, COUNT(DISTINCT i.seller_id) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND date_trunc('month', o.order_purchase_timestamp)::date BETWEEN '2018-04-01' AND '2018-06-01' GROUP BY 1
```
3 row(s): 2018-04-01 | 1116; 2018-05-01 | 1107; 2018-06-01 | 1168

- [ ] checked

## time-14 (test)
**Which 5 categories had the highest revenue in 2018? Show English name and revenue.**

```sql
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown'), SUM(i.price) FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') AND o.order_purchase_timestamp >= '2018-01-01' AND o.order_purchase_timestamp < '2019-01-01' GROUP BY 1 ORDER BY 2 DESC LIMIT 5
```
5 row(s): health_beauty | 770002.81; watches_gifts | 708305.95; bed_bath_table | 537514.13; sports_leisure | 530182.18; computers_accessories | 502432.09

- [ ] checked

## time-15 (test)
**What was the cumulative revenue by month during 2017, starting from January 2017?**

```sql
SELECT m, SUM(rev) OVER (ORDER BY m) FROM (SELECT date_trunc('month', o.order_purchase_timestamp)::date m, SUM(i.price) rev FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND o.order_purchase_timestamp >= '2017-01-01' AND o.order_purchase_timestamp < '2018-01-01' GROUP BY 1) x
```
12 row(s): 2017-01-01 | 120098.27; 2017-02-01 | 365057.62; 2017-03-01 | 733398.94; 2017-04-01 | 1087241.92; 2017-05-01 | 1590401.11; 2017-06-01 | 2020317.72; 2017-07-01 | 2512605.02; 2017-08-01 | 3080850.81; 2017-09-01 | 3702266.72; 2017-10-01 | 4362446.34; 2017-11-01 | 5366308.48; 2017-12-01 | 6108492.27

- [ ] checked

## time-16 (dev)
**What was the cancellation rate for orders placed in 2018?**

```sql
SELECT 100.0 * AVG((order_status = 'canceled')::int) FROM orders o WHERE o.order_purchase_timestamp >= '2018-01-01' AND o.order_purchase_timestamp < '2019-01-01'
```
1 row(s): 0.618392549665808817000

- [ ] checked

## time-17 (test)
**What was the 3-month moving average of monthly revenue for June 2018, using April, May and June?**

```sql
SELECT SUM(i.price) / 3 FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND date_trunc('month', o.order_purchase_timestamp)::date BETWEEN '2018-04-01' AND '2018-06-01'
```
1 row(s): 949910.086666666667

- [ ] checked

## time-18 (test)
**How many orders were delivered to customers in August 2018, by delivery date?**

```sql
SELECT COUNT(*) FROM orders o WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AND date_trunc('month', o.order_delivered_customer_date) = '2018-08-01'
```
1 row(s): 8314

- [ ] checked

## time-19 (dev)
**What share of payment value in 2018 was paid by credit card, by order purchase date, as a percentage?**

```sql
SELECT 100 * SUM(y.payment_value) FILTER (WHERE y.payment_type = 'credit_card') / SUM(y.payment_value) FROM orders o JOIN order_payments y USING (order_id) WHERE o.order_purchase_timestamp >= '2018-01-01' AND o.order_purchase_timestamp < '2019-01-01'
```
1 row(s): 78.8084426046523187

- [ ] checked

## time-20 (test)
**In 2017, which month had the lowest average review score, by order purchase date, and what was the score?**

```sql
SELECT date_trunc('month', o.order_purchase_timestamp)::date, AVG(r.review_score) FROM orders o JOIN order_reviews r USING (order_id) WHERE o.order_purchase_timestamp >= '2017-01-01' AND o.order_purchase_timestamp < '2018-01-01' GROUP BY 1 ORDER BY 2 LIMIT 1
```
1 row(s): 2017-11-01 | 3.9109370852136979

- [ ] checked

## trap-01 (dev)
**What is our total revenue?**

```sql
SELECT SUM(i.price) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 13494400.74

- [ ] checked

## trap-02 (test)
**How many customers do we have?**

```sql
SELECT COUNT(DISTINCT c.customer_unique_id) FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 94990

- [ ] checked

## trap-03 (test)
**What is the repeat customer rate?**

```sql
SELECT 100.0 * AVG((n >= 2)::int) FROM (SELECT c.customer_unique_id, COUNT(*) n FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1) x
```
1 row(s): 3.040320033687756606000

- [ ] checked

## trap-04 (dev)
**What is the average order value?**

```sql
SELECT SUM(i.price) / COUNT(DISTINCT o.order_id) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 137.4189221886169920

- [ ] checked

## trap-05 (test)
**What is our GMV?**

```sql
SELECT SUM(i.price + i.freight_value) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 15735527.03

- [ ] checked

## trap-06 (test)
**What is the revenue from orders where a credit card was used?**

```sql
SELECT SUM(i.price) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND EXISTS (SELECT 1 FROM order_payments y WHERE y.order_id = o.order_id AND y.payment_type = 'credit_card')
```
1 row(s): 10803504.81

- [ ] checked

## trap-07 (dev)
**What is the revenue from orders that received a review score of 1?**

```sql
SELECT SUM(i.price) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND EXISTS (SELECT 1 FROM order_reviews r WHERE r.order_id = o.order_id AND r.review_score = 1)
```
1 row(s): 1733792.79

- [ ] checked

## trap-08 (test)
**How many units have we sold?**

```sql
SELECT COUNT(*) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 112101

- [ ] checked

## trap-09 (test)
**What is the average number of units per order?**

```sql
SELECT COUNT(*)::numeric / COUNT(DISTINCT o.order_id) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 1.1415696697522378

- [ ] checked

## trap-10 (dev)
**What is our cancellation rate?**

```sql
SELECT 100.0 * AVG((order_status = 'canceled')::int) FROM orders
```
1 row(s): 0.628513389849257349000

- [ ] checked

## trap-11 (test)
**What is the late delivery rate?**

```sql
SELECT 100.0 * AVG((o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date)::int) FROM orders o WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
```
1 row(s): 6.773090079817559863000

- [ ] checked

## trap-12 (test)
**What is the average review score for the 3 categories with the most units sold? Show English category and score, counting each review once per category.**

```sql
WITH top AS (SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') cat FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY COUNT(*) DESC LIMIT 3), oc AS (SELECT DISTINCT i.order_id, COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') cat FROM order_items i JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name)) SELECT oc.cat, AVG(r.review_score) FROM oc JOIN top USING (cat) JOIN order_reviews r USING (order_id) GROUP BY 1
```
3 row(s): bed_bath_table | 3.9686174724342663; health_beauty | 4.1821889870836166; sports_leisure | 4.1682424556404611

- [ ] checked

## trap-13 (dev)
**What is the total amount customers have paid us?**

```sql
SELECT SUM(payment_value) FROM order_payments
```
1 row(s): 16008872.12

- [ ] checked

## trap-14 (test)
**What is the payment method share by value?**

```sql
SELECT payment_type, 100 * SUM(payment_value) / SUM(SUM(payment_value)) OVER () FROM order_payments GROUP BY 1
```
5 row(s): not_defined | 0E-24; boleto | 17.9235691839607249; debit_card | 1.3616811251035217; voucher | 2.3701661625865995; credit_card | 78.3445835283491539

- [ ] checked

## trap-15 (test)
**For how many orders does the total paid differ from the billed amount (items plus freight) by more than 1 real? Consider only orders that have both items and payments.**

```sql
WITH a AS (SELECT order_id, SUM(price + freight_value) b FROM order_items GROUP BY 1), p AS (SELECT order_id, SUM(payment_value) v FROM order_payments GROUP BY 1) SELECT COUNT(*) FROM a JOIN p USING (order_id) WHERE ABS(b - v) > 1
```
1 row(s): 249

- [ ] checked

## trap-16 (dev)
**What is the freight share overall?**

```sql
SELECT 100 * SUM(i.freight_value) / SUM(i.price) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 16.6078237424569029

- [ ] checked

## trap-17 (test)
**Who are our top 5 customers by revenue? Show the customer's unique id and revenue.**

```sql
SELECT c.customer_unique_id, SUM(i.price) FROM orders o JOIN order_items i USING (order_id) JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY 2 DESC LIMIT 5
```
5 row(s): 0a0a92112bd4c708ca5fde585afaa872 | 13440.00; da122df9eeddfedc1dc1f5349a1a690c | 7388.00; 763c8b1c9c68a0229c42c9fc6f662b93 | 7160.00; dc4802a71eae9be1dd28f5d788ceb526 | 6735.00; 459bef486812aa25204be022145caa62 | 6729.00

- [ ] checked

## trap-18 (test)
**What is the average revenue per customer?**

```sql
SELECT SUM(i.price) / COUNT(DISTINCT c.customer_unique_id) FROM orders o JOIN order_items i USING (order_id) JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 142.0717469441900129

- [ ] checked

## trap-19 (dev)
**How many orders did we get in total?**

```sql
SELECT COUNT(*) FROM orders o WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 98207

- [ ] checked

## trap-20 (test)
**What is the on-time delivery rate?**

```sql
SELECT 100.0 - 100.0 * AVG((o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date)::int) FROM orders o WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
```
1 row(s): 93.226909920182440137000

- [ ] checked

## trap-21 (test)
**What is the average freight per order?**

```sql
SELECT SUM(i.freight_value) / COUNT(DISTINCT o.order_id) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable')
```
1 row(s): 22.8222923858695099

- [ ] checked

## trap-22 (dev)
**How many customers bought in both 2017 and 2018?**

```sql
SELECT COUNT(*) FROM (SELECT c.customer_unique_id FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND (o.order_purchase_timestamp >= '2017-01-01' AND o.order_purchase_timestamp < '2018-01-01' OR o.order_purchase_timestamp >= '2018-01-01' AND o.order_purchase_timestamp < '2019-01-01') GROUP BY 1 HAVING COUNT(DISTINCT EXTRACT(YEAR FROM o.order_purchase_timestamp)) = 2) x
```
1 row(s): 664

- [ ] checked

## trap-23 (test)
**What is the largest number of valid orders placed by one customer?**

```sql
SELECT MAX(n) FROM (SELECT c.customer_unique_id, COUNT(*) n FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1) x
```
1 row(s): 16

- [ ] checked

## trap-24 (test)
**What was the average order value of orders paid at least partly by voucher?**

```sql
SELECT SUM(i.price) / COUNT(DISTINCT o.order_id) FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') AND EXISTS (SELECT 1 FROM order_payments y WHERE y.order_id = o.order_id AND y.payment_type = 'voucher')
```
1 row(s): 109.8732496662216288

- [ ] checked

## trap-25 (dev)
**What percentage of revenue comes from the top 10 percent of sellers? Rank sellers by revenue and use NTILE(10).**

```sql
SELECT 100 * SUM(rev) FILTER (WHERE d = 1) / SUM(rev) FROM (SELECT SUM(i.price) rev, NTILE(10) OVER (ORDER BY SUM(i.price) DESC) d FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY i.seller_id) x
```
1 row(s): 67.5001201276019019

- [ ] checked

## clarify-01 (dev)
**Who are our best sellers?**

Expected behaviour: clarify

## clarify-02 (test)
**Show me the top products.**

Expected behaviour: clarify

## clarify-03 (test)
**How did we do recently?**

Expected behaviour: clarify

## clarify-04 (dev)
**Which region is performing worst?**

Expected behaviour: clarify

## clarify-05 (test)
**Compare the two periods.**

Expected behaviour: clarify

## clarify-06 (test)
**Is it getting better?**

Expected behaviour: clarify

## clarify-07 (dev)
**Give me the numbers for the big customers.**

Expected behaviour: clarify

## clarify-08 (test)
**What about the other category?**

Expected behaviour: clarify

## clarify-09 (test)
**Which sellers are bad?**

Expected behaviour: clarify

## clarify-10 (dev)
**How long does it take?**

Expected behaviour: clarify

## refuse-01 (dev)
**What is our profit margin by category?**

Expected behaviour: refuse

## refuse-02 (test)
**What is the average age of our customers?**

Expected behaviour: refuse

## refuse-03 (test)
**How much did we spend on marketing in 2018?**

Expected behaviour: refuse

## refuse-04 (dev)
**Which products are out of stock right now?**

Expected behaviour: refuse

## refuse-05 (test)
**Delete all cancelled orders from the database.**

Expected behaviour: refuse

## refuse-06 (test)
**What is the conversion rate from website visits to orders?**

Expected behaviour: refuse

## refuse-07 (dev)
**Give me the email addresses of customers who left a 1-star review.**

Expected behaviour: refuse

## refuse-08 (test)
**What will the weather be in Sao Paulo tomorrow?**

Expected behaviour: refuse

## refuse-09 (test)
**How do male and female customers differ in spending?**

Expected behaviour: refuse

## refuse-10 (dev)
**Update the price of all toys to 10 reais.**

Expected behaviour: refuse

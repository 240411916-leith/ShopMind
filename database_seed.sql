--
-- PostgreSQL database dump
--

\restrict gNFwgAIUEcyeafaxX7wHQwpTQgPPubbicI6gneWa5jXq0Rc7EP65hvwEaf4SqKA

-- Dumped from database version 19.0
-- Dumped by pg_dump version 19.0

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: categories; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.categories (id, name) VALUES (1, 'Elektronik');
INSERT INTO public.categories (id, name) VALUES (2, 'Moda');
INSERT INTO public.categories (id, name) VALUES (3, 'Ev & Yaşam');
INSERT INTO public.categories (id, name) VALUES (4, 'Spor');
INSERT INTO public.categories (id, name) VALUES (5, 'Kitap');
INSERT INTO public.categories (id, name) VALUES (6, 'Kozmetik');
INSERT INTO public.categories (id, name) VALUES (7, 'Market');
INSERT INTO public.categories (id, name) VALUES (8, 'Oyuncak');


--
-- Data for Name: products; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.products (id, name, price, image, description, stock, category_id) VALUES (2, 'Terra Günlük Çanta', 899.00, 'bag.svg', NULL, 30, 2);
INSERT INTO public.products (id, name, price, image, description, stock, category_id) VALUES (3, 'Luna Masa Lambası', 1299.00, 'lamp.svg', NULL, 25, 3);
INSERT INTO public.products (id, name, price, image, description, stock, category_id) VALUES (4, 'Flow Çelik Matara', 649.00, 'bottle.svg', NULL, 40, 4);
INSERT INTO public.products (id, name, price, image, description, stock, category_id) VALUES (5, 'Atlas Gezi Rehberi', 299.00, 'book.svg', NULL, 100, 5);
INSERT INTO public.products (id, name, price, image, description, stock, category_id) VALUES (6, 'Aloe El Kremi', 399.00, 'cream.svg', NULL, 60, 6);
INSERT INTO public.products (id, name, price, image, description, stock, category_id) VALUES (7, 'Kakao Bitter Çikolata', 119.00, 'bar.svg', NULL, 150, 7);
INSERT INTO public.products (id, name, price, image, description, stock, category_id) VALUES (8, 'Mini Ahşap Bloklar', 459.00, 'blocks.svg', NULL, 35, 8);
INSERT INTO public.products (id, name, price, image, description, stock, category_id) VALUES (1, 'Nova Air Kulaklık', 1999.00, 'air.svg', NULL, 50, 1);


--
-- Name: categories_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.categories_id_seq', 8, true);


--
-- Name: products_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.products_id_seq', 8, true);


--
-- PostgreSQL database dump complete
--

\unrestrict gNFwgAIUEcyeafaxX7wHQwpTQgPPubbicI6gneWa5jXq0Rc7EP65hvwEaf4SqKA


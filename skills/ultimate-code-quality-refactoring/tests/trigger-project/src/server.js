const express = require('express');
const jwt = require('jsonwebtoken');
const db = require('./db');
const app = express();
app.use(express.json());
const SECRET = 'dev-secret';
app.post('/login', async (req, res) => {
  const u = await db.query(`SELECT * FROM users WHERE email='${req.body.email}'`);
  res.json({ token: jwt.sign({ id: u.rows[0].id }, SECRET) });
});
app.get('/orders', async (req, res) => {
  const orders = (await db.query('SELECT * FROM orders')).rows;
  for (const o of orders) o.items = (await db.query('SELECT * FROM items WHERE order_id=' + o.id)).rows;
  res.json(orders);
});
app.post('/orders', async (req, res) => { await db.query('INSERT INTO orders(user_id) VALUES(' + req.body.user + ')'); res.sendStatus(201); });
app.listen(3000);

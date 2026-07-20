import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { PieChart, Pie, Cell } from 'recharts';
import { useApi } from '../hooks/useApi';

const Dashboard = () => {
  const { data: summary, loading, error } = useApi('/users/1/summary'); // Assuming user ID 1 for demo
  const { data: expensesByCategory } = useApi('/users/1/expenses-by-category');
  const { data: monthlyTrends } = useApi('/users/1/monthly-trends');

  if (loading) return <motion.div>Loading...</motion.div>;
  if (error) return <motion.div>Error: {error.message}</motion.div>;

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
    }).format(amount);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.5 }}
      className="min-h-screen bg-gray-50 py-8"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.h1
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="mb-8 text-3xl font-bold text-gray-800"
        >
          Dashboard Keuangan
        </h1>

        {/* Summary Cards */}
        <div className="grid gap-6 mb-8 sm:grid-cols-2 lg:grid-cols-4">
          {/* Total Income */}
          <motion.div
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="bg-white rounded-lg shadow-md p-6"
          >
            <h3 className="mb-2 text-sm font-medium text-gray-500">Total Pemasukkan</h3>
            <p className="text-2xl font-bold text-green-600">
              {formatCurrency(summary?.total_income || 0)}
            </p>
          </motion.div>

          {/* Total Expenses */}
          <motion.div
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="bg-white rounded-lg shadow-md p-6"
          >
            <h3 className="mb-2 text-sm font-medium text-gray-500">Total Pengeluaran</h3>
            <p className="text-2xl font-bold text-red-600">
              {formatCurrency(summary?.total_expenses || 0)}
            </p>
          </motion.div>

          {/* Net Savings */}
          <motion.div
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="bg-white rounded-lg shadow-md p-6"
          >
            <h3 className="mb-2 text-sm font-medium text-gray-500">Tabungan Bersih</h3>
            <p className="text-2xl font-bold text-blue-600">
              {formatCurrency(summary?.net_savings || 0)}
            </p>
          </motion.div>

          {/* Transaction Count */}
          <motion.div
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="bg-white rounded-lg shadow-md p-6"
          >
            <h3 className="mb-2 text-sm font-medium text-gray-500">Jumlah Transaksi</h3>
            <p className="text-2xl font-bold text-purple-600">
              {summary?.transaction_count || 0}
            </p>
          </motion.div>
        </div>

        {/* Charts */}
        <div className="grid gap-6 mb-8">
          {/* Expenses by Category (Pie Chart) */}
          <motion.div
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="bg-white rounded-lg shadow-md p-6"
          >
            <h3 className="mb-4 text-lg font-medium text-gray-800">
              Pengeluaran per Kategori
            </h3>
            <div>
              {expensesByCategory && Object.keys(expensesByCategory).length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={Object.entries(expensesByCategory).map(([category, amount]) => ({
                        name: category,
                        value: amount,
                      }))}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={80}
                      labelLine={false}
                      label={({ name, value, percent }) =>
                        `${name}: ${formatCurrency(value)}`
                      }
                    >
                      {Object.entries(expensesByCategory).map((_, index) => (
                        <Cell key={`cell-${index}`} fill={`#${((index + 1) * 0xFFFFFF) >> 0
                          .toString(16)
                          .padStart(6, '0')}`} />
                      ))}
                    </Pie>
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-center text-gray-500">Belum ada data pengeluaran</p>
              )}
            </div>
          </motion.div>

          {/* Monthly Trends (Bar Chart) */}
          <motion.div
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="bg-white rounded-lg shadow-md p-6"
          >
            <h3 className="mb-4 text-lg font-medium text-gray-800">
              Tren Bulanan
            </h3>
            <div>
              {monthlyTrends && monthlyTrends.months.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart
                    data={monthlyTrends.months.map((month, index) => ({
                      month,
                      income: monthlyTrends.income[index] || 0,
                      expenses: monthlyTrends.expenses[index] || 0,
                    }))}
                    margin={{ top: 20, right: 30, left: 0, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                    <YAxis tickFormatter={(value) => formatCurrency(value)} />
                    <Tooltip
                      formatter={(value) => formatCurrency(value)}
                      labelFormatter={(value) => `Bulan ${value}`}
                    />
                    <Legend verticalAlign="top" height={36} />
                    <Bar dataKey="income" label="Pemasukatan" barSize={20} fill="#4caf50" />
                    <Bar dataKey="expenses" label="Pengeluaran" barSize={20} fill="#f44336" />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-center text-gray-500">Belum ada data transaksi</p>
              )}
            </div>
          </motion.div>
        </div>

        {/* Recent Transactions */}
        <motion.div
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="bg-white rounded-lg shadow-md p-6"
        >
          <h3 className="mb-4 text-lg font-medium text-gray-800">
            Transaksi Terbaru
          </h3>
          <div className="space-y-4">
            {summary?.recent_transactions?.map((txn, index) => (
              <motion.div
                key={txn.id}
                initial={{ x: -20, opacity: 0 }}
                animate={{ x: 0, opacity: 1 }}
                exit={{ x: -20, opacity: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                className="flex items-center justify-between p-4 border-b"
              >
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 rounded-full flex items-center justify-center bg-blue-100 text-blue-500">
                    {txn.category?.name ? txn.category.name.charAt(0).toUpperCase() : '?'}
                  </div>
                  <div>
                    <p className="font-medium">{txn.description}</p>
                    <p className="text-sm text-gray-500">
                      {new Date(txn.transaction_date).toLocaleDateString('id-ID')}
                    </p>
                  </div>
                </div>
                <p className={`font-medium ${
                  txn.txn_type === 'income' ? 'text-green-600' : 'text-red-600'
                }`}>
                  {formatCurrency(txn.amount)}
                </p>
              </motion.div>
            )) : (
              <p className="text-center text-gray-500 py-8">Belum ada transaksi</p>
            )}
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
};

export default Dashboard;
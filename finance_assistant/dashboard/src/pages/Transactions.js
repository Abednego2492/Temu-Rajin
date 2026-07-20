import React from 'react';
import { motion } from 'framer-motion';
import { useApi } from '../hooks/useApi';
import { formatCurrency } from '../lib/utils';

const Transactions = () => {
  const { data: transactions, loading, error } = useApi('/users/1/transactions/');
  const { data: categories } = useApi('/users/1/categories/');

  if (loading) return <motion.div>Loading...</motion.div>;
  if (error) return <motion.div>Error: {error.message}</motion.div>;

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('id-ID', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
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
        <motion.h1
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="mb-6 text-3xl font-bold text-gray-800"
        >
          Manajemen Transaksi
        </h1>

        {/* Add Transaction Form */}
        <motion.div
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="bg-white rounded-lg shadow-md p-6 mb-8"
        >
          <h2 className="mb-4 text-lg font-medium text-gray-800">Tambah Transaksi Baru</h2>
          <form className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Deskripsi</label>
                <input
                  type="text"
                  required
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Jumlah (Rp)</label>
                <input
                  type="number"
                  required
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Tipe</label>
                <select
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="expense">Pengeluaran</option>
                  <option value="income">Pemasukan</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Kategori</label>
                <select
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">Pilih kategori</option>
                  {categories?.map((cat) => (
                    <option key={cat.id} value={cat.id}>
                      {cat.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Tanggal</label>
              <input
                type="date"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <button
              type="submit"
              className="w-full bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors duration-200"
            >
              Simpan Transaksi
            </button>
          </form>
        </motion.div>

        {/* Transactions List */}
        <motion.div
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="bg-white rounded-lg shadow-md p-6"
        >
          <h2 className="mb-4 text-lg font-medium text-gray-800">Daftar Transaksi</h2>
          {transactions?.length > 0 ? (
            <div className="space-y-3">
              {transactions.map((txn) => (
                <motion.div
                  key={txn.id}
                  initial={{ x: -20, opacity: 0 }}
                  animate={{ x: 0, opacity: 1 }}
                  exit={{ x: -20, opacity: 0 }}
                  transition={{ duration: 0.5 }}
                  className="flex items-center justify-between p-4 border-b"
                >
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 rounded-full flex items-center justify-center bg-blue-100 text-blue-500">
                      {txn.category?.name ? txn.category.name.charAt(0).toUpperCase() : '?'}
                    </div>
                    <div>
                      <p className="font-medium">{txn.description}</p>
                      <p className="text-sm text-gray-500">
                        {formatDate(txn.transaction_date)}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <p className={`font-medium ${
                      txn.txn_type === 'income' ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {formatCurrency(txn.amount)}
                    </p>
                    <span className={`text-xs px-2 py-1 rounded-full ${
                      txn.txn_type === 'income' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }`}>
                      {txn.txn_type === 'income' ? 'Pemasukan' : 'Pengeluaran'}
                    </span>
                  </div>
                </motion.div>
              ))}
            </div>
          ) : (
            <p className="text-center text-gray-500 py-8">Belum ada transaksi</p>
          )}
        </motion.div>
      </div>
    </motion.div>
  );
};

export default Transactions;
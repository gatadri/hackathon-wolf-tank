'use client';

import { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiPlus, HiSearch, HiTrash, HiShoppingCart, HiCash, HiUserAdd, HiUser } from 'react-icons/hi';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Modal from '@/components/ui/Modal';
import Table from '@/components/ui/Table';
import Badge from '@/components/ui/Badge';

interface CartItem {
  producto_id: number;
  nombre: string;
  cantidad: number;
  precio_unitario: number;
}

export default function VentasPage() {
  const [ventas, setVentas] = useState([]);
  const [totalCount, setTotalCount] = useState(0);
  const [page, setPage] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [showPOS, setShowPOS] = useState(false);
  const [productos, setProductos] = useState([]);
  const [searchProd, setSearchProd] = useState('');
  const [cart, setCart] = useState<CartItem[]>([]);
  const [metodo, setMetodo] = useState('efectivo');
  const [isSaving, setIsSaving] = useState(false);

  // Cliente selector
  const [clientes, setClientes] = useState<any[]>([]);
  const [searchCliente, setSearchCliente] = useState('');
  const [selectedCliente, setSelectedCliente] = useState<any>(null);
  const [showClienteSearch, setShowClienteSearch] = useState(false);
  const [showNewCliente, setShowNewCliente] = useState(false);
  const [newClienteForm, setNewClienteForm] = useState({ nombre: '', telefono: '' });

  useEffect(() => { fetchVentas(); }, [page]);

  const fetchVentas = async () => {
    try {
      const response = await api.get('/ventas/', { params: { page } });
      setVentas(response.data.results || response.data);
      setTotalCount(response.data.count || (response.data.results || response.data).length);
    } catch (error) {
      toast.error('Error al cargar ventas');
    } finally {
      setIsLoading(false);
    }
  };

  const fetchProductos = async (q: string) => {
    try {
      const response = await api.get('/productos/', { params: { search: q } });
      setProductos(response.data.results || response.data);
    } catch (error) {}
  };

  const fetchClientes = async (q: string) => {
    try {
      const response = await api.get('/clientes/', { params: { search: q } });
      setClientes(response.data.results || response.data);
    } catch (error) {}
  };

  const openPOS = () => {
    setCart([]);
    setSelectedCliente(null);
    setSearchCliente('');
    setShowPOS(true);
    fetchProductos('');
    fetchClientes('');
  };

  const addToCart = (producto: any) => {
    const existing = cart.find(i => i.producto_id === producto.id);
    if (existing) {
      setCart(cart.map(i => i.producto_id === producto.id ? { ...i, cantidad: i.cantidad + 1 } : i));
    } else {
      setCart([...cart, { producto_id: producto.id, nombre: producto.nombre, cantidad: 1, precio_unitario: parseFloat(producto.precio_venta) }]);
    }
  };

  const removeFromCart = (producto_id: number) => {
    setCart(cart.filter(i => i.producto_id !== producto_id));
  };

  const updateQty = (producto_id: number, cantidad: number) => {
    if (cantidad <= 0) { removeFromCart(producto_id); return; }
    setCart(cart.map(i => i.producto_id === producto_id ? { ...i, cantidad } : i));
  };

  const total = cart.reduce((sum, i) => sum + i.cantidad * i.precio_unitario, 0);

  const handleNewCliente = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const response = await api.post('/clientes/registro_rapido/', newClienteForm);
      setSelectedCliente(response.data);
      setShowNewCliente(false);
      setNewClienteForm({ nombre: '', telefono: '' });
      toast.success('Cliente registrado');
    } catch (error) { toast.error('Error al registrar cliente'); }
  };

  const handleVenta = async () => {
    if (cart.length === 0) { toast.error('Agrega productos al carrito'); return; }
    setIsSaving(true);

    try {
      await api.post('/ventas/crear_venta_rapida/', {
        cliente_id: selectedCliente?.id || null,
        detalles: cart.map(i => ({ producto_id: i.producto_id, cantidad: i.cantidad, precio_unitario: i.precio_unitario })),
        pagos: [{ metodo, monto: total }],
        descuento: 0,
      });
      toast.success('Venta registrada');
      setShowPOS(false);
      fetchVentas();
    } catch (error: any) {
      toast.error(error.response?.data?.error || 'Error al procesar venta');
    } finally {
      setIsSaving(false);
    }
  };

  const columns = [
    { key: 'id', label: 'ID', render: (val: number) => `#${val}` },
    { key: 'cliente_nombre', label: 'Cliente', render: (val: string) => val || 'Sin cliente' },
    { key: 'total', label: 'Total', render: (val: number) => <span className="font-semibold">S/ {parseFloat(String(val)).toFixed(2)}</span> },
    { key: 'estado', label: 'Estado', render: (_: any, row: any) => (
      <Badge variant={row.estado === 'completado' ? 'success' : row.estado === 'pendiente' ? 'warning' : 'danger'}>
        {row.estado_display}
      </Badge>
    )},
    { key: 'created_at', label: 'Fecha', render: (val: string) => new Date(val).toLocaleDateString('es-ES') },
  ];

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Ventas</h1>
            <p className="text-sm text-gray-500 mt-1">Punto de venta y registro</p>
          </div>
          <Button onClick={openPOS} icon={<HiShoppingCart className="w-4 h-4" />}>Nueva Venta</Button>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <Table columns={columns} data={ventas} isLoading={isLoading} emptyMessage="No hay ventas registradas" totalCount={totalCount} page={page} onPageChange={setPage} />
        </div>
      </div>

      {/* POS Modal */}
      <Modal isOpen={showPOS} onClose={() => setShowPOS(false)} title="Nueva Venta" size="xl">
        <div className="grid grid-cols-2 gap-6">
          {/* Left: Productos */}
          <div>
            {/* Cliente selector */}
            <div className="mb-4 p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">Cliente (opcional)</span>
                <div className="flex gap-1">
                  <button onClick={() => { setShowClienteSearch(!showClienteSearch); fetchClientes(''); }} className="text-xs text-pink-600 hover:underline flex items-center gap-1">
                    <HiSearch className="w-3 h-3" /> Buscar
                  </button>
                  <span className="text-gray-300">|</span>
                  <button onClick={() => setShowNewCliente(true)} className="text-xs text-pink-600 hover:underline flex items-center gap-1">
                    <HiUserAdd className="w-3 h-3" /> Nuevo
                  </button>
                </div>
              </div>
              {selectedCliente ? (
                <div className="flex items-center justify-between bg-white p-2 rounded border">
                  <div className="flex items-center gap-2">
                    <HiUser className="w-4 h-4 text-pink-600" />
                    <span className="text-sm font-medium">{selectedCliente.nombre}</span>
                    <span className="text-xs text-gray-400">{selectedCliente.telefono}</span>
                  </div>
                  <button onClick={() => setSelectedCliente(null)} className="text-xs text-red-500 hover:underline">Quitar</button>
                </div>
              ) : (
                <p className="text-xs text-gray-400">Sin cliente asignado</p>
              )}
              {showClienteSearch && !selectedCliente && (
                <div className="mt-2">
                  <input type="text" placeholder="Nombre o telefono..." value={searchCliente} onChange={(e) => { setSearchCliente(e.target.value); fetchClientes(e.target.value); }} className="w-full px-3 py-1.5 border border-gray-300 rounded text-sm mb-1" />
                  <div className="max-h-32 overflow-y-auto">
                    {clientes.slice(0, 5).map((c: any) => (
                      <button key={c.id} onClick={() => { setSelectedCliente(c); setShowClienteSearch(false); }} className="w-full text-left p-1.5 hover:bg-pink-50 rounded text-sm">
                        {c.nombre} <span className="text-gray-400">- {c.telefono}</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Buscar productos */}
            <div className="relative mb-3">
              <HiSearch className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input type="text" placeholder="Buscar producto..." value={searchProd} onChange={(e) => { setSearchProd(e.target.value); fetchProductos(e.target.value); }} className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-pink-500" />
            </div>
            <div className="max-h-52 overflow-y-auto space-y-1">
              {productos.map((p: any) => (
                <button key={p.id} onClick={() => addToCart(p)} className="w-full flex items-center justify-between p-2 rounded-lg hover:bg-gray-50 text-left">
                  <div>
                    <p className="text-sm font-medium text-gray-900">{p.nombre}</p>
                    <p className="text-xs text-gray-500">Stock: {parseFloat(p.stock_actual).toFixed(0)}</p>
                  </div>
                  <span className="text-sm font-semibold text-pink-600">S/ {parseFloat(p.precio_venta).toFixed(2)}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Right: Carrito */}
          <div className="border-l pl-6">
            <h3 className="text-sm font-semibold text-gray-700 mb-3">Carrito</h3>
            {cart.length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-8">Agrega productos</p>
            ) : (
              <div className="space-y-2 max-h-48 overflow-y-auto">
                {cart.map((item) => (
                  <div key={item.producto_id} className="flex items-center justify-between p-2 bg-gray-50 rounded-lg">
                    <div className="flex-1">
                      <p className="text-sm font-medium">{item.nombre}</p>
                      <p className="text-xs text-gray-500">S/ {item.precio_unitario.toFixed(2)} c/u</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <input type="number" min="1" value={item.cantidad} onChange={(e) => updateQty(item.producto_id, parseInt(e.target.value))} className="w-14 px-2 py-1 border rounded text-sm text-center" />
                      <button onClick={() => removeFromCart(item.producto_id)} className="p-1 hover:bg-red-50 rounded">
                        <HiTrash className="w-4 h-4 text-red-500" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}

            <div className="mt-4 pt-4 border-t">
              <div className="flex justify-between text-lg font-bold mb-4">
                <span>Total:</span>
                <span className="text-pink-600">S/ {total.toFixed(2)}</span>
              </div>
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-1">Metodo de pago</label>
                <select value={metodo} onChange={(e) => setMetodo(e.target.value)} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm">
                  <option value="efectivo">Efectivo</option>
                  <option value="transferencia">Transferencia</option>
                  <option value="qr">QR</option>
                  <option value="tarjeta">Tarjeta</option>
                </select>
              </div>
              <Button onClick={handleVenta} isLoading={isSaving} className="w-full" icon={<HiCash className="w-4 h-4" />}>
                Procesar Venta
              </Button>
            </div>
          </div>
        </div>
      </Modal>

      {/* New Cliente Modal */}
      <Modal isOpen={showNewCliente} onClose={() => setShowNewCliente(false)} title="Nuevo Cliente Rapido" size="sm">
        <form onSubmit={handleNewCliente} className="space-y-4">
          <Input label="Nombre *" required value={newClienteForm.nombre} onChange={(e) => setNewClienteForm({ ...newClienteForm, nombre: e.target.value })} />
          <Input label="Telefono *" required value={newClienteForm.telefono} onChange={(e) => setNewClienteForm({ ...newClienteForm, telefono: e.target.value })} />
          <div className="flex gap-3">
            <Button variant="secondary" type="button" onClick={() => setShowNewCliente(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" className="flex-1">Registrar</Button>
          </div>
        </form>
      </Modal>
    </Layout>
  );
}

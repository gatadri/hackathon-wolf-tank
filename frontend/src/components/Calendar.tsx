'use client';

import { useState } from 'react';
import { HiChevronLeft, HiChevronRight } from 'react-icons/hi';

interface CalendarEvent {
  id: number | string;
  date: string; // YYYY-MM-DD
  title: string;
  color?: string;
  type?: string;
  data?: any;
}

interface CalendarProps {
  events: CalendarEvent[];
  onEventClick?: (event: CalendarEvent) => void;
}

const DIAS = ['Dom', 'Lun', 'Mar', 'Mie', 'Jue', 'Vie', 'Sab'];
const MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];

export default function Calendar({ events, onEventClick }: CalendarProps) {
  const [currentDate, setCurrentDate] = useState(new Date());

  const year = currentDate.getFullYear();
  const month = currentDate.getMonth();

  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  const today = new Date();
  const isToday = (day: number) => today.getFullYear() === year && today.getMonth() === month && today.getDate() === day;

  const getEventsForDay = (day: number) => {
    const dateStr = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    return events.filter(e => e.date === dateStr);
  };

  const prevMonth = () => setCurrentDate(new Date(year, month - 1, 1));
  const nextMonth = () => setCurrentDate(new Date(year, month + 1, 1));

  const days = [];
  for (let i = 0; i < firstDay; i++) days.push(null);
  for (let d = 1; d <= daysInMonth; d++) days.push(d);

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-4 border-b">
        <h3 className="text-lg font-semibold text-gray-900">{MESES[month]} {year}</h3>
        <div className="flex gap-1">
          <button onClick={prevMonth} className="p-2 rounded-lg hover:bg-gray-100"><HiChevronLeft className="w-4 h-4" /></button>
          <button onClick={() => setCurrentDate(new Date())} className="px-3 text-sm font-medium hover:bg-gray-100 rounded-lg">Hoy</button>
          <button onClick={nextMonth} className="p-2 rounded-lg hover:bg-gray-100"><HiChevronRight className="w-4 h-4" /></button>
        </div>
      </div>

      {/* Days header */}
      <div className="grid grid-cols-7 border-b">
        {DIAS.map(d => (
          <div key={d} className="px-2 py-2 text-xs font-medium text-gray-500 text-center">{d}</div>
        ))}
      </div>

      {/* Days grid */}
      <div className="grid grid-cols-7">
        {days.map((day, i) => {
          if (day === null) return <div key={i} className="h-24 border-r border-b bg-gray-50" />;
          const dayEvents = getEventsForDay(day);
          return (
            <div key={i} className={`h-24 border-r border-b p-1.5 overflow-hidden ${isToday(day) ? 'bg-pink-50' : ''}`}>
              <div className={`text-xs font-semibold mb-1 ${isToday(day) ? 'text-pink-600' : 'text-gray-700'}`}>{day}</div>
              <div className="space-y-0.5">
                {dayEvents.slice(0, 2).map(ev => (
                  <button
                    key={ev.id}
                    onClick={() => onEventClick?.(ev)}
                    className="w-full text-left text-[10px] px-1.5 py-0.5 rounded truncate text-white hover:opacity-80"
                    style={{ backgroundColor: ev.color || '#EC4899' }}
                    title={ev.title}
                  >
                    {ev.title}
                  </button>
                ))}
                {dayEvents.length > 2 && (
                  <div className="text-[10px] text-gray-500 px-1.5">+{dayEvents.length - 2} mas</div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

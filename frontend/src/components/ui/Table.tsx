import { ReactNode } from 'react';

interface Column<T> {
  key: string;
  header: string;
  render: (row: T) => ReactNode;
  align?: 'left' | 'right' | 'center';
}

interface Props<T> {
  columns: Column<T>[];
  rows: T[];
  emptyMessage?: string;
  onRowClick?: (row: T) => void;
}

export function Table<T>({ columns, rows, emptyMessage = 'No data', onRowClick }: Props<T>) {
  if (rows.length === 0) {
    return <div className="text-center py-8 text-text-muted text-sm">{emptyMessage}</div>;
  }
  return (
    <div className="overflow-x-auto -mx-5 px-5">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border-dark">
            {columns.map((col) => (
              <th
                key={col.key}
                className={`py-3 px-2 text-xs font-medium text-text-muted uppercase tracking-wide text-${col.align || 'left'}`}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr
              key={i}
              onClick={onRowClick ? () => onRowClick(row) : undefined}
              className={`border-b border-border-dark/50 ${onRowClick ? 'cursor-pointer hover:bg-background-dark/50' : ''}`}
            >
              {columns.map((col) => (
                <td key={col.key} className={`py-3 px-2 text-text-muted text-${col.align || 'left'}`}>
                  {col.render(row)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
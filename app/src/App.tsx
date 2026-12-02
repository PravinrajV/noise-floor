import { Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { Ledger } from './routes/Ledger'
import { Review } from './routes/Review'
import { Sheet } from './routes/Sheet'
import { Todo } from './routes/Todo'

export function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Ledger />} />
        <Route path="sheet" element={<Sheet />} />
        <Route path="review" element={<Review />} />
        <Route path="todo" element={<Todo />} />
        <Route path="*" element={<Ledger />} />
      </Route>
    </Routes>
  )
}

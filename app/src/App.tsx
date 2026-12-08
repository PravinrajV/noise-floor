import { Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { ChoicesProvider } from './data/ChoicesProvider'
import { Ledger } from './routes/Ledger'
import { Method } from './routes/Method'
import { Review } from './routes/Review'
import { Sheet } from './routes/Sheet'
import { Todo } from './routes/Todo'

export function App() {
  return (
    <ChoicesProvider>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Ledger />} />
          <Route path="sheet" element={<Sheet />} />
          <Route path="review" element={<Review />} />
          <Route path="todo" element={<Todo />} />
          <Route path="method" element={<Method />} />
          <Route path="*" element={<Ledger />} />
        </Route>
      </Routes>
    </ChoicesProvider>
  )
}

import { BrowserRouter, Routes, Route } from 'react-router-dom';
import StudentsList from './pages/StudentsList';
import StudentDetail from './pages/StudentDetail';
import Summary from './pages/Summary';

function App() {
  return (
    <BrowserRouter>
      <nav>
        <a href="/">Students</a> | <a href="/summary">Summary</a>
      </nav>
      <Routes>
        <Route path="/" element={<StudentsList />} />
        <Route path="/students/:admissionNo" element={<StudentDetail />} />
        <Route path="/summary" element={<Summary />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
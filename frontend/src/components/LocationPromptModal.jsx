import { useState } from 'react';
import { MapPin, Navigation } from 'lucide-react';

export default function LocationPromptModal({ onLocationAcquired, onClose }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  const [mode, setMode] = useState('choice'); // choice, manual
  const [city, setCity] = useState('');
  const [state, setState] = useState('');
  const [country, setCountry] = useState('');

  const detectLocation = () => {
    setLoading(true);
    setError(null);
    if (!navigator.geolocation) {
      setError('Geolocation is not supported by your browser');
      setLoading(false);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords;
        onLocationAcquired({ type: 'coords', lat: latitude, lon: longitude });
        setLoading(false);
      },
      (err) => {
        setError('Failed to detect location. Please enter it manually.');
        setLoading(false);
        setMode('manual');
      }
    );
  };

  const submitManual = (e) => {
    e.preventDefault();
    if (!city || !country) {
      setError('Please fill in City and Country');
      return;
    }
    onLocationAcquired({ type: 'city', city, state, country });
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-white/90 backdrop-blur-sm px-4">
      <div className="bg-white border-2 border-black p-8 max-w-md w-full shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] relative overflow-hidden">
        
        <div className="flex flex-col items-center text-center space-y-4 mb-8">
          <div className="border-2 border-black p-4">
            <MapPin className="w-8 h-8 text-black" />
          </div>
          <h2 className="text-2xl font-medium text-black uppercase tracking-wider">Welcome to IQAir System</h2>
          <p className="text-black font-medium text-sm">
            To provide accurate real-time air quality data, we need your current location.
          </p>
        </div>

        {error && (
            <div className="bg-white border-2 border-black text-black font-medium p-3 text-sm mb-4">
                ERROR: {error}
            </div>
        )}

        {mode === 'choice' ? (
          <div className="space-y-4">
            <button 
              onClick={detectLocation}
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 bg-black hover:bg-white hover:text-black border-2 border-black text-white font-medium py-3 px-6 transition-all duration-200 uppercase"
            >
              <Navigation className="w-5 h-5" />
              {loading ? 'Detecting Location...' : 'Detect My Location'}
            </button>
            <button 
              onClick={() => setMode('manual')}
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 bg-white hover:bg-black hover:text-white border-2 border-black text-black font-medium py-3 px-6 transition-all duration-200 uppercase"
            >
              Enter Location Manually
            </button>
            {onClose && (
              <button 
                onClick={onClose}
                className="w-full flex items-center justify-center gap-2 bg-transparent hover:bg-black hover:text-white border-2 border-black text-black font-medium py-3 px-6 transition-all duration-200 uppercase"
              >
                Back
              </button>
            )}
          </div>
        ) : (
          <form onSubmit={submitManual} className="space-y-4">
            <input type="text" placeholder="City (e.g. Los Angeles)" value={city} onChange={e => setCity(e.target.value)} className="w-full px-4 py-3 text-black border-2 border-black focus:ring-0 focus:outline-none focus:bg-gray-100 placeholder-gray-500 font-medium" />
            <input type="text" placeholder="State/Union Territory (Optional)" value={state} onChange={e => setState(e.target.value)} className="w-full px-4 py-3 text-black border-2 border-black focus:ring-0 focus:outline-none focus:bg-gray-100 placeholder-gray-500 font-medium" />
            <input type="text" placeholder="Country (e.g. USA)" value={country} onChange={e => setCountry(e.target.value)} className="w-full px-4 py-3 text-black border-2 border-black focus:ring-0 focus:outline-none focus:bg-gray-100 placeholder-gray-500 font-medium" />
            
            <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setMode('choice')} className="flex-1 py-3 text-black border-2 border-black font-medium hover:bg-black hover:text-white transition-colors uppercase">Back</button>
                <button type="submit" className="flex-1 bg-black hover:bg-white hover:text-black border-2 border-black text-white font-medium flex items-center justify-center gap-2 py-3 transition-colors uppercase">
                    <MapPin className="w-4 h-4" /> Save
                </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}

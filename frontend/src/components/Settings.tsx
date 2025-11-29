import { useState, useRef } from 'react'
import { Download, RefreshCw, Database, CheckCircle, AlertCircle, Upload } from 'lucide-react'
import { useLoadDemoData, useSyncChampions, useChampions, useImportChampions } from '../hooks/useChampions'

export default function Settings() {
  const { data } = useChampions()
  const loadDemo = useLoadDemoData()
  const syncChampions = useSyncChampions()
  const importChampions = useImportChampions()
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleLoadDemo = async () => {
    try {
      const result = await loadDemo.mutateAsync()
      setMessage({ type: 'success', text: result.message })
    } catch {
      setMessage({ type: 'error', text: 'Failed to load demo data' })
    }
  }

  const handleSync = async () => {
    try {
      const result = await syncChampions.mutateAsync()
      setMessage({ type: 'success', text: result.message })
    } catch (error) {
      setMessage({
        type: 'error',
        text: 'Failed to sync. Make sure Raid Toolkit is running.',
      })
    }
  }

  const handleImportClick = () => {
    fileInputRef.current?.click()
  }

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    try {
      const text = await file.text()
      const json = JSON.parse(text)

      // Handle different JSON structures
      let champions: Record<string, unknown>[]
      if (Array.isArray(json)) {
        champions = json
      } else if (json.champions && Array.isArray(json.champions)) {
        champions = json.champions
      } else if (json.heroes && Array.isArray(json.heroes)) {
        champions = json.heroes
      } else {
        throw new Error('Invalid JSON format. Expected array or object with champions/heroes array.')
      }

      const result = await importChampions.mutateAsync(champions)
      let msg = result.message
      if (result.errors && result.errors.length > 0) {
        msg += ` (${result.errors.length} errors)`
      }
      setMessage({ type: 'success', text: msg })
    } catch (error) {
      setMessage({
        type: 'error',
        text: error instanceof Error ? error.message : 'Failed to import JSON file',
      })
    }

    // Reset file input
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  return (
    <div className="max-w-2xl">
      <h2 className="text-2xl font-bold mb-6">Settings</h2>

      {/* Status */}
      <section className="bg-rsl-dark rounded-lg p-6 mb-6">
        <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
          <Database size={20} />
          Data Status
        </h3>

        <div className="flex items-center justify-between">
          <span className="text-gray-400">Champions loaded:</span>
          <span className="font-bold">{data?.count || 0}</span>
        </div>
      </section>

      {/* Messages */}
      {message && (
        <div
          className={`flex items-center gap-2 p-4 rounded-lg mb-6 ${
            message.type === 'success'
              ? 'bg-green-900/20 border border-green-500 text-green-400'
              : 'bg-red-900/20 border border-red-500 text-red-400'
          }`}
        >
          {message.type === 'success' ? (
            <CheckCircle size={20} />
          ) : (
            <AlertCircle size={20} />
          )}
          {message.text}
        </div>
      )}

      {/* Actions */}
      <section className="bg-rsl-dark rounded-lg p-6 space-y-4">
        <h3 className="text-lg font-bold mb-4">Data Management</h3>

        {/* Load Demo Data */}
        <div className="flex items-start justify-between p-4 bg-rsl-darker rounded-lg">
          <div>
            <h4 className="font-medium">Load Demo Data</h4>
            <p className="text-sm text-gray-400 mt-1">
              Load sample champion data to try out the app without Raid Toolkit.
            </p>
          </div>
          <button
            onClick={handleLoadDemo}
            disabled={loadDemo.isPending}
            className="flex items-center gap-2 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-600 px-4 py-2 rounded-lg whitespace-nowrap transition-colors"
          >
            <Download size={18} />
            {loadDemo.isPending ? 'Loading...' : 'Load Demo'}
          </button>
        </div>

        {/* Sync from Raid Toolkit */}
        <div className="flex items-start justify-between p-4 bg-rsl-darker rounded-lg">
          <div>
            <h4 className="font-medium">Sync from Raid Toolkit</h4>
            <p className="text-sm text-gray-400 mt-1">
              Pull your actual champion data from the game.
              <br />
              <span className="text-yellow-500">
                Requires Raid Toolkit running + game open (Windows only)
              </span>
            </p>
          </div>
          <button
            onClick={handleSync}
            disabled={syncChampions.isPending}
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 px-4 py-2 rounded-lg whitespace-nowrap transition-colors"
          >
            <RefreshCw size={18} className={syncChampions.isPending ? 'animate-spin' : ''} />
            {syncChampions.isPending ? 'Syncing...' : 'Sync Now'}
          </button>
        </div>

        {/* Import JSON */}
        <div className="flex items-start justify-between p-4 bg-rsl-darker rounded-lg">
          <div>
            <h4 className="font-medium">Import from JSON</h4>
            <p className="text-sm text-gray-400 mt-1">
              Import champion data from a JSON file export.
              <br />
              <span className="text-green-500">
                Works on any platform - use Raid Toolkit export or game data
              </span>
            </p>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept=".json"
            onChange={handleFileChange}
            className="hidden"
          />
          <button
            onClick={handleImportClick}
            disabled={importChampions.isPending}
            className="flex items-center gap-2 bg-green-600 hover:bg-green-700 disabled:bg-gray-600 px-4 py-2 rounded-lg whitespace-nowrap transition-colors"
          >
            <Upload size={18} />
            {importChampions.isPending ? 'Importing...' : 'Import JSON'}
          </button>
        </div>
      </section>

      {/* Info */}
      <section className="mt-6 p-4 border border-gray-700 rounded-lg">
        <h3 className="font-bold mb-2">About Raid Toolkit</h3>
        <p className="text-sm text-gray-400">
          Raid Toolkit is a third-party tool that reads your game data.
          It requires the desktop app to be installed and the game to be running.
        </p>
        <a
          href="https://raidtoolkit.com/"
          target="_blank"
          rel="noopener noreferrer"
          className="text-purple-400 hover:text-purple-300 text-sm mt-2 inline-block"
        >
          Learn more at raidtoolkit.com →
        </a>
      </section>
    </div>
  )
}

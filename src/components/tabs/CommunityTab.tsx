import React from 'react';
import { motion } from 'motion/react';
import { Users, CloudLightning, Network } from 'lucide-react';
import { format } from 'date-fns';

interface CommunityTabProps {
  communityBoard: any[];
}

export const CommunityTab: React.FC<CommunityTabProps> = ({ communityBoard }) => {
  return (
    <motion.div 
      id="community-tab"
      key="community"
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: -20 }}
      className="glass-panel p-8 h-full flex flex-col gap-6"
    >
      <div className="flex items-center gap-4">
        <div className="w-12 h-12 rounded-full bg-blue-500/20 flex items-center justify-center">
          <Users className="w-6 h-6 text-blue-400" />
        </div>
        <div>
          <h2 className="text-2xl font-bold">Community Sharing</h2>
          <p className="text-xs opacity-50 font-mono uppercase">Local Node Exchange • Reducing Regional Waste</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 overflow-y-auto">
        {communityBoard.map(item => (
          <div key={item.id} className="bg-white/5 p-5 rounded-2xl border border-white/5 hover:border-blue-500/30 transition-all">
            <div className="flex justify-between items-start mb-4">
              <div className="font-bold text-lg">{item.name}</div>
              <div className="text-[9px] font-mono bg-blue-500/20 text-blue-400 px-2 py-0.5 rounded-full border border-blue-500/30 uppercase">
                {item.donor_id}
              </div>
            </div>
            <div className="space-y-2 text-xs opacity-70">
              <div className="flex items-center gap-2">
                <CloudLightning className="w-3.5 h-3.5" />
                Expires: {format(new Date(item.expiry_at), 'MMM dd, HH:mm')}
              </div>
              <div className="flex items-center gap-2">
                <Network className="w-3.5 h-3.5" />
                {item.location}
              </div>
            </div>
            <button className="w-full mt-6 py-2 rounded-xl bg-blue-500/10 border border-blue-500/30 text-blue-400 text-[10px] font-mono uppercase font-bold hover:bg-blue-500/20 transition-all">
              Request Item
            </button>
          </div>
        ))}
      </div>
    </motion.div>
  );
};

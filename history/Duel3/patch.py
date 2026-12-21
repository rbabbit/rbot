from pathlib import Path
src=Path('../../DumbBot-EngineReview/warzone2100-4.7.0/src')
for name in ['main.cpp','quickjs_backend.cpp','multiint.cpp']:
 s=(src/name).read_text(encoding='utf8')
 if name=='multiint.cpp':
  key='autoLobbyNotReadyKickRoutine(now);'
  assert s.count(key)==1
  s=s.replace(key,key+'''
 // Only this exhibition room can start on spectator readiness alone.
 if (NetPlay.isHost && headlessGameMode() && getHostLaunch()==HostLaunch::Autohost
     && game.maxPlayers==3 && strncmp(game.map,"RO_Duel_3",9)==0)
 {
     static std::chrono::steady_clock::time_point since{};
     bool viewer=false;
     for(unsigned i=0;i<NetPlay.players.size();++i)
     {
         if(i!=selectedPlayer && NetPlay.players[i].allocated && NetPlay.players[i].isSpectator
            && NetPlay.players[i].ready) viewer=true;
     }
     if (!viewer || !multiplayPlayersReady() || !bInActualHostedLobby)
         since={};
     else if(since==std::chrono::steady_clock::time_point{})
         since=now;
     else if(now-since>=std::chrono::seconds(8))
     {
         since={};
         startMultiplayerGame();
         return MultiMessagesResult::StoppedJoining;
     }
 }
''')
 Path(name).write_text(s,encoding='utf8')

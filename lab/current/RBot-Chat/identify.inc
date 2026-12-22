        // Read the opponent's bounded, numeric history only for the builtin 1v1 player.
        // Never expose a public key, old name, or other players' records to scripts.
        std::string prior = "N";
        if (game.maxPlayers == 2 && (player == 0 || player == 1) &&
            game.blindMode == BLIND_MODE::NONE && NetPlay.players[1-player].allocated)
        {
            auto id = getOutputPlayerIdentity(1-player).publicHashString();
            if (id.size()==64)
            {
                fprintf(stderr,"RBCHATID %s\n",id.c_str());
                std::ifstream history("/var/lib/rblab/banter.db");
                std::string key, value;
                for (unsigned i=0; i<18000 && history>>key>>value; ++i)
                {
                    if (key!=id) continue;
                    if (value.size()<=61 && value.size()%2==1 &&
                        std::string("RLW").find(value[0])!=std::string::npos &&
                        value.find_first_not_of("0123456789abcdef",1)==std::string::npos)
                        prior=value;
                    break;
                }
            }
        }
        auto marker=selected.find("RBCHATMEM");
        if (marker==std::string::npos) return false;
        selected.replace(marker,9,prior);
        auto seedMarker=selected.find("RBCHATSEED");
        if (seedMarker==std::string::npos) return false;
        selected.replace(seedMarker,10,std::to_string(static_cast<unsigned>(std::chrono::steady_clock::now().time_since_epoch().count())));
